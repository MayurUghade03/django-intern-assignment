from rest_framework import status
from rest_framework.test import APITestCase

from product.models import Product
from vendor.models import Vendor
from .models import VendorProductMapping


class VendorProductMappingAPITestCase(APITestCase):
    def setUp(self):
        self.vendor = Vendor.objects.create(name='Vendor A', code='VEND-A', description='Vendor A')
        self.product_1 = Product.objects.create(name='Product A', code='PROD-A', description='Product A')
        self.product_2 = Product.objects.create(name='Product B', code='PROD-B', description='Product B')

    def test_prevent_duplicate_mapping(self):
        VendorProductMapping.objects.create(vendor=self.vendor, product=self.product_1, primary_mapping=True)
        payload = {
            'vendor_id': self.vendor.id,
            'product_id': self.product_1.id,
            'primary_mapping': False,
            'is_active': True,
        }
        response = self.client.post('/api/vendor-product-mappings/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_only_one_primary_mapping_per_vendor(self):
        VendorProductMapping.objects.create(vendor=self.vendor, product=self.product_1, primary_mapping=True)
        payload = {
            'vendor_id': self.vendor.id,
            'product_id': self.product_2.id,
            'primary_mapping': True,
            'is_active': True,
        }
        response = self.client.post('/api/vendor-product-mappings/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_non_primary_mapping(self):
        payload = {
            'vendor_id': self.vendor.id,
            'product_id': self.product_1.id,
            'primary_mapping': False,
            'is_active': True,
        }
        response = self.client.post('/api/vendor-product-mappings/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
