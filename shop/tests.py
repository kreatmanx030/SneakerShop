from django.test import TestCase
from django.contrib.auth.models import User
from .models import Profile, Sneaker, SneakerSize, Cart, Order
from .forms import UserRegisterForm, ProfileForm


class ProfileModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')

    def test_profile_creation(self):
        profile = Profile.objects.create(user=self.user, address='Test Address')
        self.assertEqual(profile.user.username, 'testuser')
        self.assertEqual(profile.address, 'Test Address')
        self.assertEqual(str(profile), f'Profile of {self.user.username}')


class SneakerModelTest(TestCase):
    def test_sneaker_creation(self):
        sneaker = Sneaker.objects.create(brand='Nike', model='Air Max', price=100.00)
        self.assertEqual(sneaker.brand, 'Nike')
        self.assertEqual(sneaker.model, 'Air Max')
        self.assertEqual(sneaker.price, 100.00)
        self.assertEqual(str(sneaker), f'{sneaker.brand} {sneaker.model}')


class SneakerSizeModelTest(TestCase):
    def setUp(self):
        self.sneaker = Sneaker.objects.create(brand='Adidas', model='Ultraboost', price=150.00)

    def test_sneaker_size_creation(self):
        size = SneakerSize.objects.create(sneaker=self.sneaker, size=42)
        self.assertEqual(size.sneaker.brand, 'Adidas')
        self.assertEqual(size.size, 42)
        self.assertEqual(str(size), f'{self.sneaker} size {size.size}')


class CartModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cartuser', password='cartpass')
        self.sneaker = Sneaker.objects.create(brand='Puma', model='RS-X', price=120.00)
        self.size = SneakerSize.objects.create(sneaker=self.sneaker, size=40)

    def test_cart_creation(self):
        cart_item = Cart.objects.create(user=self.user, sneaker_size=self.size, quantity=2)
        self.assertEqual(cart_item.user.username, 'cartuser')
        self.assertEqual(cart_item.sneaker_size.size, 40)
        self.assertEqual(cart_item.quantity, 2)
        self.assertEqual(str(cart_item), f'{self.user.username} - {self.size} x{cart_item.quantity}')


class OrderModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='orderuser', password='orderpass')
        self.sneaker = Sneaker.objects.create(brand='Reebok', model='Classic', price=80.00)
        self.size = SneakerSize.objects.create(sneaker=self.sneaker, size=38)

    def test_order_creation(self):
        order = Order.objects.create(user=self.user, sneaker_size=self.size, quantity=1, status='pending')
        self.assertEqual(order.user.username, 'orderuser')
        self.assertEqual(order.sneaker_size.size, 38)
        self.assertEqual(order.quantity, 1)
        self.assertEqual(order.status, 'pending')
        self.assertEqual(str(order), f'Order by {self.user.username} for {self.size} x{order.quantity}')


class UserRegisterFormTest(TestCase):
    def test_valid_form(self):
        form_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'strongpassword123',
            'password2': 'strongpassword123'
        }
        form = UserRegisterForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_invalid_form_password_mismatch(self):
        form_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'strongpassword123',
            'password2': 'differentpassword'
        }
        form = UserRegisterForm(data=form_data)
        self.assertFalse(form.is_valid())


class ProfileFormTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='profileuser', password='profilepass')

    def test_valid_form(self):
        form_data = {
            'address': 'New Address'
        }
        form = ProfileForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_save(self):
        profile = Profile.objects.create(user=self.user, address='Old Address')
        form_data = {
            'address': 'Updated Address'
        }
        form = ProfileForm(data=form_data, instance=profile)
        if form.is_valid():
            form.save()
            profile.refresh_from_db()
            self.assertEqual(profile.address, 'Updated Address')