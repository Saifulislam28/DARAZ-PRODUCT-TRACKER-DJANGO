from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from tracker.models import Product
from tracker.forms import SignupForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import authenticate,login,logout

def signup(request):
    if request.user.is_authenticated:
        return redirect('add_product')
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('add_product')
    else:
        form = SignupForm()
    context = {

        'form':form
    }        
    return render(request,'signup.html',context)

def user_login(request): 
    if request.user.is_authenticated:
        return redirect('add_product')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                return redirect('add_product')
            else:
                form.add_error(None, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    context = {
        'form': form 
    }
    return render(request, 'login.html', context)


def user_logout(request):
    logout(request)
    return redirect('user_login')