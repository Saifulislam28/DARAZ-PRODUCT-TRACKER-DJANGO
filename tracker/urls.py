from django.urls import path
from . import views

urlpatterns = [
    path('', views.add_product, name='add_product'),
    path('confirm/', views.confirm_add_product, name='confirm_add_product'),
]
