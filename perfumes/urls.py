from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),                    
    path('shop/', views.shop, name='shop'),               
    path('add-to-cart/<int:perfume_id>/', views.add_to_cart, name='add_to_cart'),
    path('about-us/', views.about_us, name='about_us'),   
    # path('shop/', views.shop, name='shop'),
    path('shop/<int:perfume_id>/', views.perfume_detail, name='perfume_detail'),
    path("cart/", views.cart, name="cart"),
    path('subscribe/', views.subscribe, name='subscribe'),
    path('increase/<int:perfume_id>/', views.increase_quantity, name='increase_quantity'),
    path('decrease/<int:perfume_id>/', views.decrease_quantity, name='decrease_quantity'),
    path('remove/<int:perfume_id>/', views.remove_from_cart, name='remove_from_cart'),
    # path('checkout/', views.checkout, name='checkout'),
    # path('order-success/', views.order_success, name='order_success'),
    path('checkout/', views.checkout, name='checkout'),
    path('payment/', views.payment, name='payment'),
    path('order-success/', views.order_success, name='order_success'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('cancel-order/', views.cancel_order, name='cancel_order'),
    path('perfume/<int:perfume_id>/', views.perfume_detail, name='perfume_detail'),
    
]




