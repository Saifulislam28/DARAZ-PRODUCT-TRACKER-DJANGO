from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Product

class SignupForm(UserCreationForm): 
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ['username', 'email', 'password1','password2']


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['url','target_price','is_dynamic']
        widgets = {

            'url': forms.URLInput(attrs={'class':'w-full p-3 border rounded'}),
            'target_price': forms.NumberInput(attrs={'class':'w-full p-3 border rounded'}),

        }

        