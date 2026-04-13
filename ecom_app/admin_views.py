from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt

from ecom_app.forms import ProductForm
from ecom_app.models import Product, Order


@user_passes_test(lambda u: u.is_superuser, login_url='admin_login')

@csrf_exempt

def admin_dashboard_view(request):
    products = Product.objects.all().order_by('-created')
    return render(request, 'ecom_app/admin/admin_dashboard.html', {'products': products})

@user_passes_test(lambda u: u.is_superuser, login_url='admin_login')
@csrf_exempt
def add_product_view(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_dashboard')
    else:
        form = ProductForm()
    return render(request, 'ecom_app/admin/product_form.html', {'form': form, 'title': 'Add Product'})

@user_passes_test(lambda u: u.is_superuser, login_url='admin_login')
def edit_product_view(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('admin_dashboard')
    else:
        form = ProductForm(instance=product)
    return render(request, 'ecom_app/admin/product_form.html', {'form': form, 'title': 'Edit Product', 'product': product})

@user_passes_test(lambda u: u.is_superuser, login_url='admin_login')
@csrf_exempt
def delete_product_view(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        return redirect('admin_dashboard')
    return render(request, 'ecom_app/admin/product_confirm_delete.html', {'product': product})


@user_passes_test(lambda u: u.is_superuser, login_url='admin_login')

def purchase_history(request):
    orders = Order.objects.all().order_by('-created')
    return render(request, 'ecom_app/admin/purchase_history.html', {'orders': orders})