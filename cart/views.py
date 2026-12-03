
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import CartItem
from products.models import Product


@login_required(login_url='login')
def add_to_cart(request, id):
    product = get_object_or_404(Product, id=id)

    if product.stock <= 0:
        return redirect('cart')

    cart_item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product
    )

    if not created and cart_item.quantity < product.stock:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('cart')


@login_required(login_url='login')
def cart_detail(request):
    cart_items = CartItem.objects.filter(
        user=request.user
    ).select_related('product')

    total = sum(item.total_price() for item in cart_items)

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total,
    })


@login_required(login_url='login')
def update_quantity(request, id, action):
    item = get_object_or_404(
        CartItem,
        id=id,
        user=request.user
    )

    if action == 'increase':
        if item.quantity < item.product.stock:
            item.quantity += 1
            item.save()

    elif action == 'decrease':
        if item.quantity > 1:
            item.quantity -= 1
            item.save()

    return redirect('cart')


@login_required(login_url='login')
def remove_from_cart(request, id):
    item = get_object_or_404(
        CartItem,
        id=id,
        user=request.user
    )

    item.delete()
    return redirect('cart')



