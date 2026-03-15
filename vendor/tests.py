from rest_framework import status
from rest_framework.test import APITestCase

from .models import Vendor


class VendorAPITestCase(APITestCase):
    def test_create_vendor(self):
        payload = {
            'name': 'Vendor One',
            'code': 'VEND-001',
            'description': 'Primary vendor',
            'is_active': True,
        }
        response = self.client.post('/api/vendors/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Vendor.objects.count(), 1)

    def test_unique_vendor_code_validation(self):
        Vendor.objects.create(name='Existing', code='VEND-EXIST', description='Existing vendor')
        payload = {
            'name': 'Duplicate',
            'code': 'VEND-EXIST',
            'description': 'Duplicate code',
            'is_active': True,
        }
        response = self.client.post('/api/vendors/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('code', response.data)

    def test_soft_delete_vendor(self):
        vendor = Vendor.objects.create(name='Delete Me', code='DEL-001', description='To be deactivated')
        response = self.client.delete(f'/api/vendors/{vendor.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        vendor.refresh_from_db()
        self.assertFalse(vendor.is_active)
