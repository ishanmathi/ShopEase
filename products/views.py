



from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Avg, Count
from .models import Product, Category, Review


def home(request):

    categories = Category.objects.all()

    products = Product.objects.annotate(
        average_rating=Avg('reviews__rating'),
        review_count=Count('reviews')
    )

    # Product search
    query = request.GET.get('q')

    if query:
        products = products.filter(name__icontains=query)

    # Category filtering
    category_id = request.GET.get('category')

    if category_id:
        products = products.filter(category_id=category_id)

    # Product sorting
    sort_by = request.GET.get('sort')

    if sort_by == 'price_low':
        products = products.order_by('price')

    elif sort_by == 'price_high':
        products = products.order_by('-price')

    elif sort_by == 'newest':
        products = products.order_by('-created_at')

    elif sort_by == 'name':
        products = products.order_by('name')

    else:
        products = products.order_by('-created_at')

    context = {
        'categories': categories,
        'products': products,
        'query': query,
        'selected_category': category_id,
        'sort_by': sort_by,
    }

    return render(request, 'home.html', context)


def product_detail(request, id):

    product = get_object_or_404(
        Product.objects.annotate(
            average_rating=Avg('reviews__rating'),
            review_count=Count('reviews')
        ),
        id=id
    )

    # Submit product review
    if request.method == 'POST':

        if not request.user.is_authenticated:
            return redirect('login')

        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '').strip()

        if not rating or not comment:
            messages.error(
                request,
                'Please provide a rating and review.'
            )

        elif not rating.isdigit() or int(rating) not in range(1, 6):
            messages.error(
                request,
                'Please select a valid rating.'
            )

        elif Review.objects.filter(
            product=product,
            user=request.user
        ).exists():

            messages.error(
                request,
                'You have already reviewed this product.'
            )

        else:
            Review.objects.create(
                product=product,
                user=request.user,
                rating=int(rating),
                comment=comment
            )

            messages.success(
                request,
                'Your review was submitted successfully!'
            )

            return redirect('product_detail', id=product.id)

    # Display product reviews
    reviews = product.reviews.all().order_by('-created_at')

    context = {
        'product': product,
        'reviews': reviews,
    }

    return render(request, 'product_detail.html', context)
