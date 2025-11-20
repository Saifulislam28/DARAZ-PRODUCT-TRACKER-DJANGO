from django.core.management.base import BaseCommand
from apscheduler.schedulers.blocking import BlockingScheduler
from django_apscheduler.jobstores import DjangoJobStore, register_events
from django_apscheduler.models import DjangoJobExecution
from tracker.models import Product
from tracker.scraper import scrape_price
from tracker.utils import send_price_drop_email
from django.db import connection
import pytz
import time

JOB_ID = "check_price_drops_job"

def check_price_drops():
    print("🔁 Running price check...")
    products = Product.objects.all()
    for product in products:
        print(f"Checking {product.id} | {product.url} | dynamic={product.is_dynamic}")
        try:
            price = scrape_price(product.url) if product.is_dynamic else scrape_price(product.url)

            if price is None:
                print(f"⚠️ Skipping {product.url} — price not found or timed out.")
                continue

            print(f"✅ {product.url} -> {price}")
            product.last_price = price

            if price <= product.target_price and not product.email_sent:
                try:
                    send_price_drop_email(product.user, product.url, price)
                    product.email_sent = True
                    print(f"📩 Email sent to {product.user.email}")
                except Exception as e:
                    print("❌ Email send failed:", e)

            elif price > product.target_price and product.email_sent:
                product.email_sent = False
                print(f"🔁 Reset email_sent for {product.url}")

            product.save()


            time.sleep(1)

        except Exception as e:
            print("❌ Error checking product:", e)
    print("✅ Price check complete.")

class Command(BaseCommand):
    help = "Starts APScheduler to check product prices"

    def handle(self, *args, **options):

        try:
            DjangoJobExecution.objects.all().delete()
            self.stdout.write(self.style.SUCCESS("🧹 Cleared old job executions"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error clearing old executions: {e}"))


        try:
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM sqlite_sequence WHERE name='django_apscheduler_djangojobexecution';")
            self.stdout.write(self.style.SUCCESS("🔁 Reset execution sequence (sqlite)"))
        except Exception:

            pass

        scheduler = BlockingScheduler(timezone=pytz.timezone("Asia/Karachi"))
        scheduler.add_jobstore(DjangoJobStore(), "default")


        scheduler.add_job(
            check_price_drops,
            "interval",
            minutes=3,              
            id=JOB_ID,
            max_instances=1,
            coalesce=True,
            replace_existing=True,
            misfire_grace_time=300,   
        )

        register_events(scheduler)
        self.stdout.write(self.style.SUCCESS("Scheduler started..."))
        try:
            scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            self.stdout.write(self.style.WARNING("Scheduler stopped."))
