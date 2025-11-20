from django.db import models
from django.contrib.auth.models import User

class Product(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    url = models.URLField()
    target_price = models.FloatField()
    last_price = models.FloatField(null=True, blank=True)
    is_dynamic = models.BooleanField(default=True)   
    email_sent = models.BooleanField(default=False)   
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.url} - {self.last_price}"
