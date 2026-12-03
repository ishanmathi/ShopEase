

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction

from .models import Order, OrderItem
from cart.models import CartItem



@login_required(login_url='login')
def checkout(request):

    cart_items = CartItem.objects.filter(
        user=request.user
    ).select_related('product')

    if not cart_items.exists():
        messages.warning(request, 'Your cart is empty!')
        return redirect('cart')

    total = sum(
        item.total_price() for item in cart_items
    )

    if request.method == 'POST':

        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        state = request.POST.get('state')
        postal_code = request.POST.get('postal_code')

        with transaction.atomic():

            # Check product stock before placing order
            for item in cart_items:
                if item.quantity > item.product.stock:
                    messages.error(
                        request,
                        f'Insufficient stock for {item.product.name}.'
                    )
                    return redirect('cart')

            # Create order
            order = Order.objects.create(
                user=request.user,
                full_name=full_name,
                email=email,
                phone=phone,
                address=address,
                city=city,
                state=state,
                postal_code=postal_code,
                total_amount=total
            )

            # Save ordered products and update stock
            for item in cart_items:

                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )

                item.product.stock -= item.quantity
                item.product.save()

            # Clear customer's cart
            cart_items.delete()

        return render(request, 'order_success.html', {
            'order': order
        })

    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'total': total
    })
@login_required(login_url='login')
def my_orders(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, 'my_orders.html', {
        'orders': orders
    })
@login_required(login_url='login')
def order_detail(request, id):

    order = get_object_or_404(
        Order,
        id=id,
        user=request.user
    )

    return render(request, 'order_detail.html', {
        'order': order
    })