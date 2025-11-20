from django.core.mail import send_mail
from django.conf import settings

def send_price_drop_email(user,url,target_price):
    subject = "Price Drop Alert!"
    message = f"Good News {url}, Drops To {target_price}"
    from_email = settings.DEFAULT_FROM_EMAIL
    send_mail(subject,message,from_email,[user.email],fail_silently=False)
    