from django.urls import path
from . import views

urlpatterns = [
    path('', views.about, name='home'),  
    path('catalog/', views.catalog, name='catalog'), 
    path('register/', views.register, name='register'), 
    path('login/', views.login_view, name='login'), 
    path('logout/', views.logout_view, name='logout'), 
    path('profile/', views.profile, name='profile'),  
    path('add_to_cart/', views.add_to_cart, name='add_to_cart'), 
    path('cart/', views.cart, name='cart'), 
    path('remove_from_cart/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),  
    path('checkout/', views.checkout, name='checkout'),  
    path('orders/', views.admin_orders, name='admin_orders'),  
    path('accept/<int:order_id>/', views.accept_order, name='accept_order'), 
    path('pay/<int:order_id>/', views.pay_order, name='pay_order'),  
]