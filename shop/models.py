from django.db import models
from django.contrib.auth.models import AbstractUser

class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    permissions = models.ManyToManyField('auth.Permission', blank=True)

    def __str__(self):
        return self.name

class Profile(AbstractUser):
    address = models.TextField(blank=True)
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.username

class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class SneakerModel(models.Model):
    name = models.CharField(max_length=100)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='models')

    def __str__(self):
        return f'{self.brand.name} {self.name}'

class Sneaker(models.Model):
    sneaker_model = models.ForeignKey(SneakerModel, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='sneakers/', blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f'{self.sneaker_model}' if self.sneaker_model else 'Unknown Sneaker'

class SneakerSize(models.Model):
    sneaker = models.ForeignKey(Sneaker, on_delete=models.CASCADE, related_name='sizes')
    size = models.IntegerField()

    def __str__(self):
        return f'{self.sneaker} size {self.size}'

class Cart(models.Model):
    user = models.ForeignKey(Profile, on_delete=models.CASCADE)
    sneaker_size = models.ForeignKey(SneakerSize, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - {self.sneaker_size} x{self.quantity}'

class OrderStatus(models.Model):
    name = models.CharField(max_length=20, unique=True) 

    def __str__(self):
        return self.name

class Order(models.Model):
    user = models.ForeignKey(Profile, on_delete=models.CASCADE) 
    sneaker_size = models.ForeignKey(SneakerSize, on_delete=models.CASCADE)  
    quantity = models.PositiveIntegerField(default=1)  
    status = models.ForeignKey(OrderStatus, on_delete=models.SET_DEFAULT, default=1) 
    payment_details = models.TextField(blank=True) 
    created_at = models.DateTimeField(auto_now_add=True) 

    def __str__(self):
        return f'Order by {self.user.username} for {self.sneaker_size} x{self.quantity}'