from django.shortcuts import render
from .models import Product


def products_list(request):
    """List all products"""
    products = Product.objects.all().order_by('product_name')
    
    context = {
        'products': products,
    }
    
    return render(request, 'products/products_list.html', context)


def product_detail(request, product_id):
    """Product detail view"""
    from django.shortcuts import get_object_or_404
    product = get_object_or_404(Product, id=product_id)
    
    context = {
        'product': product,
    }
    
    return render(request, 'products/product_detail.html', context)