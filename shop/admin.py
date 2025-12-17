from django.contrib import admin
from .models import Sneaker, Order, Profile, Cart, SneakerSize, Role, OrderStatus, Brand, SneakerModel

class MyAdminSite(admin.AdminSite):
    login_redirect_url = '/admin/shop/order/'

admin_site = MyAdminSite()

class SneakerSizeInline(admin.TabularInline):
    model = SneakerSize
    extra = 5

class SneakerAdmin(admin.ModelAdmin):
    inlines = [SneakerSizeInline]

admin_site.register(Sneaker, SneakerAdmin)
admin_site.register(Order)
admin_site.register(Profile)
admin_site.register(Cart)
admin_site.register(SneakerSize)
admin_site.register(Role)
admin_site.register(OrderStatus)
admin_site.register(Brand)
admin_site.register(SneakerModel)