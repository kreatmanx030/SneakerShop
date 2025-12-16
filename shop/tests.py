from django.test import TestCase, Client
from django.urls import reverse
from .models import Profile, Sneaker, SneakerSize, Cart, Order, OrderStatus
from .forms import UserRegisterForm, ProfileForm

class ProfileModelTest(TestCase):
    def setUp(self):
        self.user = Profile.objects.create_user(username='testuser', password='testpass')

    def test_profile_creation(self):
        profile = self.user
        profile.address = 'Test Address'
        profile.save()
        self.assertEqual(profile.username, 'testuser')
        self.assertEqual(profile.address, 'Test Address')
        self.assertEqual(str(profile), 'testuser')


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

    def test_cascade_delete_sneaker_sizes(self):
        size1 = SneakerSize.objects.create(sneaker=self.sneaker, size=40)
        size2 = SneakerSize.objects.create(sneaker=self.sneaker, size=42)
        initial_count = SneakerSize.objects.count()
        self.assertEqual(initial_count, 2)
        sneaker_id = self.sneaker.id
        self.sneaker.delete()
        final_count = SneakerSize.objects.count()
        self.assertEqual(final_count, 0)


class CartModelTest(TestCase):
    def setUp(self):
        self.user = Profile.objects.create_user(username='cartuser', password='cartpass')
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
        self.user = Profile.objects.create_user(username='orderuser', password='orderpass')
        self.sneaker = Sneaker.objects.create(brand='Reebok', model='Classic', price=80.00)
        self.size = SneakerSize.objects.create(sneaker=self.sneaker, size=38)

    def test_order_creation(self):
        status, created = OrderStatus.objects.get_or_create(name='pending')
        order = Order.objects.create(user=self.user, sneaker_size=self.size, quantity=1, status=status)
        self.assertEqual(order.user.username, 'orderuser')
        self.assertEqual(order.sneaker_size.size, 38)
        self.assertEqual(order.quantity, 1)
        self.assertEqual(order.status.name, 'pending')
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
        self.user = Profile.objects.create_user(username='profileuser', password='profilepass')

    def test_valid_form(self):
        form_data = {
            'address': 'New Address'
        }
        form = ProfileForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_save(self):
        profile = self.user
        profile.address = 'Old Address'
        profile.save()
        form_data = {
            'address': 'Updated Address'
        }
        form = ProfileForm(data=form_data, instance=profile)
        if form.is_valid():
            form.save()
            profile.refresh_from_db()
            self.assertEqual(profile.address, 'Updated Address')

class AddToCartViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = Profile.objects.create_user(username='testuser', password='testpass')
        self.sneaker = Sneaker.objects.create(brand='Nike', model='Air Max', price=100.00)
        self.size = SneakerSize.objects.create(sneaker=self.sneaker, size=42)

    def test_add_to_cart_authenticated(self):
        self.client.login(username='testuser', password='testpass')
        response = self.client.post(reverse('add_to_cart'), {
            'sneaker_id': self.sneaker.id,
            'size': 42
        })
        self.assertEqual(response.status_code, 302)
        cart_item = Cart.objects.get(user=self.user, sneaker_size=self.size)
        self.assertEqual(cart_item.quantity, 1)

    def test_add_to_cart_unauthenticated(self):
        response = self.client.post(reverse('add_to_cart'), {
            'sneaker_id': self.sneaker.id,
            'size': 42
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response['Location'])

    def test_add_to_cart_invalid_size(self):
        self.client.login(username='testuser', password='testpass')
        response = self.client.post(reverse('add_to_cart'), {
            'sneaker_id': self.sneaker.id,
            'size': 50
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Cart.objects.filter(user=self.user).count(), 0)