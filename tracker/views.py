from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import ProductForm
from .scraper import scrape_price
from .models import Product

@login_required
def add_product(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            url = form.cleaned_data['url']
            target_price = form.cleaned_data['target_price']
            is_dynamic = form.cleaned_data.get('is_dynamic', True)

            details = {"price": None}
            price = scrape_price(url)
            details['price'] = price

            request.session['product_preview'] = {
                'url': url, 'target_price': target_price, 'is_dynamic': is_dynamic, 'price': price
            }
            return redirect('confirm_add_product') 

    else:
        form = ProductForm()
    return render(request, "add_product.html", {'form': form})

@login_required
def confirm_add_product(request):
    data = request.session.get('product_preview')
    if not data:
        return redirect('add_product')

    if request.method == "POST":
        prod = Product.objects.create(
            user=request.user,
            url=data['url'],
            target_price=data['target_price'],
            is_dynamic=data.get('is_dynamic', True),
            last_price=data.get('price')
        )

        del request.session['product_preview']
        return render(request, "success.html", {'product': prod})

    return render(request, "product_preview.html", {'details': data})
