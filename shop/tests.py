from django.test import TestCase, Client
from django.urls import reverse
from .models import Brand, SneakerModel, Sneaker

class CatalogAPITest(TestCase):
    def setUp(self):
        self.client = Client()
        self.brand_nike = Brand.objects.create(name='Nike')
        self.brand_adidas = Brand.objects.create(name='Adidas')
        self.model_airmax = SneakerModel.objects.create(name='Air Max', brand=self.brand_nike)
        self.model_ultraboost = SneakerModel.objects.create(name='Ultraboost', brand=self.brand_adidas)
        self.sneaker_nike = Sneaker.objects.create(sneaker_model=self.model_airmax, price=100.00)
        self.sneaker_adidas = Sneaker.objects.create(sneaker_model=self.model_ultraboost, price=120.00)

    def test_catalog_without_filters(self):
        response = self.client.get(reverse('catalog'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nike Air Max')
        self.assertContains(response, 'Adidas Ultraboost')

    def test_catalog_filter_by_brand(self):
        response = self.client.get(reverse('catalog'), {'brand': 'Nike'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nike Air Max')
        self.assertNotContains(response, 'Adidas Ultraboost')

    def test_catalog_filter_by_model(self):
        response = self.client.get(reverse('catalog'), {'model': 'Ultraboost'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Adidas Ultraboost')
        self.assertNotContains(response, 'Nike Air Max')