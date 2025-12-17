from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegisterForm, ProfileForm
from .models import Sneaker, SneakerSize, Order, Profile, Cart, OrderStatus

def about(request):
    """Отображает страницу 'О нас'"""
    return render(request, 'about.html')

def catalog(request):
    """Отображает каталог кроссовок с возможностью фильтрации по бренду и модели"""
    brand_filter = request.GET.get('brand')
    model_filter = request.GET.get('model')
    if brand_filter or model_filter:
        sneakers = Sneaker.objects.all()
        if brand_filter:
            sneakers = sneakers.filter(sneaker_model__brand__name__icontains=brand_filter)
        if model_filter:
            sneakers = sneakers.filter(sneaker_model__name__icontains=model_filter)
    else:
        sneakers = Sneaker.objects.all()
    return render(request, 'catalog.html', {'sneakers': sneakers})

def register(request):
    """Обрабатывает регистрацию нового пользователя"""
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            profile = form.save()
            login(request, profile)
            return redirect('catalog')
    else:
        form = UserRegisterForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    """Обрабатывает вход пользователя в систему"""
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        profile = authenticate(request, username=username, password=password)
        if profile:
            login(request, profile)
            if profile.is_superuser or (profile.role and profile.role.permissions.filter(codename='can_view_orders').exists()):
                return redirect('admin_orders')
            return redirect('home')
        else:
            messages.error(request, 'Неверные данные')
    return render(request, 'login.html')

def logout_view(request):
    """Выход пользователя из системы"""
    logout(request)
    return redirect('home')

@login_required
def profile(request):
    """Отображает и позволяет редактировать профиль пользователя, включая принятые заказы"""
    profile = request.user
    accepted_orders = Order.objects.filter(user=profile, status__name='accepted')
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'profile.html', {'form': form, 'profile': profile, 'accepted_orders': accepted_orders})

@login_required
def add_to_cart(request):
    """Добавляет кроссовки в корзину пользователя"""
    if request.method == 'POST':
        sneaker_id = request.POST['sneaker_id']
        size = request.POST.get('size')
        if not size:
            messages.error(request, 'Введите размер')
            return redirect('catalog')
        try:
            size = int(size)
        except ValueError:
            messages.error(request, 'Неверный размер')
            return redirect('catalog')
        sneaker = get_object_or_404(Sneaker, id=sneaker_id)
        if not SneakerSize.objects.filter(sneaker=sneaker, size=size).exists():
            messages.error(request, f'Размер {size} недоступен для этих кроссовок')
            return redirect('catalog')
        sneaker_size = SneakerSize.objects.get(sneaker=sneaker, size=size)
        cart_item, created = Cart.objects.get_or_create(
            user=request.user, sneaker_size=sneaker_size)
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        messages.success(request, 'Добавлено в корзину')
        return redirect('cart')
    return redirect('catalog')

@login_required
def cart(request):
    """Отображает содержимое корзины пользователя"""
    cart_items = Cart.objects.filter(user=request.user)
    return render(request, 'cart.html', {'cart_items': cart_items})

@login_required
def remove_from_cart(request, item_id):
    """Удаляет товар из корзины пользователя"""
    item = get_object_or_404(Cart, id=item_id, user=request.user)
    item.delete()
    messages.success(request, 'Удалено из корзины')
    return redirect('cart')

@login_required
def checkout(request):
    """Оформляет заказ из товаров в корзине"""
    if request.method == 'POST':
        cart_items = Cart.objects.filter(user=request.user)
        if not cart_items:
            messages.error(request, 'Корзина пуста')
            return redirect('cart')
        for item in cart_items:
            Order.objects.create(
                user=request.user,
                sneaker_size=item.sneaker_size,
                quantity=item.quantity)
        cart_items.delete()
        messages.success(request, 'Заявка на оплату отправлена')
        return redirect('catalog')
    else:
        return redirect('cart')

@login_required
def admin_orders(request):
    """Отображает список ожидающих заказов для администратора"""
    profile = request.user
    if not (profile.is_superuser or (profile.role and profile.role.permissions.filter(codename='can_view_orders').exists())):
        return redirect('home')
    orders = Order.objects.filter(status__name='pending')
    return render(request, 'admin_orders.html', {'orders': orders})

@login_required
def accept_order(request, order_id):
    """Принимает заказ администратором"""
    profile = request.user
    if not (profile.is_superuser or (profile.role and profile.role.permissions.filter(codename='can_accept_orders').exists())):
        return redirect('home')
    order = get_object_or_404(Order, id=order_id)
    order.status = OrderStatus.objects.get(name='accepted')
    order.save()
    messages.success(request, 'Заявка принята')
    return redirect('admin_orders')

@login_required
def pay_order(request, order_id):
    """Обрабатывает оплату принятого заказа"""
    profile = request.user
    order = get_object_or_404(Order, id=order_id, user=profile, status__name='accepted')
    if request.method == 'POST':
        card_number = request.POST['card_number']
        expiry_date = request.POST['expiry_date']
        cvv = request.POST['cvv']
        cardholder_name = request.POST['cardholder_name']
        payment_details = f"Карта: {card_number}, Срок: {expiry_date}, CVV: {cvv}, Владелец: {cardholder_name}"
        order.payment_details = payment_details
        order.status = OrderStatus.objects.get(name='paid')
        order.save()
        messages.success(request, 'Заказ оплачен')
        return redirect('profile')
    return render(request, 'pay_order.html', {'order': order})