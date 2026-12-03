

from django.urls import path
from . import views

urlpatterns = [
    path('', views.cart_detail, name='cart'),
    path('add/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('update/<int:id>/<str:action>/', views.update_quantity, name='update_quantity'),
    path('remove/<int:id>/', views.remove_from_cart, name='remove_from_cart'),
]
