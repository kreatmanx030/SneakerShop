from .models import Cart, Order
from django.db.models import Sum

def cart_count(request):
    if request.user.is_authenticated:
        count = Cart.objects.filter(user=request.user).aggregate(total=Sum('quantity'))['total'] or 0
    else:
        count = 0
    return {'cart_count': count}

def accepted_orders_count(request):
    if request.user.is_authenticated:
        count = Order.objects.filter(user=request.user, status__name='accepted').count()
    else:
        count = 0
    return {'accepted_orders_count': count}

def pending_orders_count(request):
    if request.user.is_authenticated and request.user.is_superuser:
        count = Order.objects.filter(status__name='pending').count()
    else:
        count = 0
    return {'pending_orders_count': count}