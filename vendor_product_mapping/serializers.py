from rest_framework import serializers

from product.models import Product
from product.serializers import ProductSerializer
from vendor.models import Vendor
from vendor.serializers import VendorSerializer

from .models import VendorProductMapping


class VendorProductMappingSerializer(serializers.ModelSerializer):
    vendor = VendorSerializer(read_only=True)
    product = ProductSerializer(read_only=True)
    vendor_id = serializers.PrimaryKeyRelatedField(queryset=Vendor.objects.all(), source='vendor', write_only=True)
    product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), source='product', write_only=True)

    class Meta:
        model = VendorProductMapping
        fields = [
            'id',
            'vendor',
            'product',
            'vendor_id',
            'product_id',
            'primary_mapping',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        vendor = attrs.get('vendor', getattr(self.instance, 'vendor', None))
        product = attrs.get('product', getattr(self.instance, 'product', None))
        primary_mapping = attrs.get('primary_mapping', getattr(self.instance, 'primary_mapping', False))
        is_active = attrs.get('is_active', getattr(self.instance, 'is_active', True))

        if not vendor or not product:
            raise serializers.ValidationError('Both vendor_id and product_id are required.')

        duplicate_qs = VendorProductMapping.objects.filter(vendor=vendor, product=product)
        if self.instance:
            duplicate_qs = duplicate_qs.exclude(pk=self.instance.pk)
        if duplicate_qs.exists():
            raise serializers.ValidationError('Duplicate mapping is not allowed for the same vendor and product.')

        if primary_mapping and is_active:
            primary_qs = VendorProductMapping.objects.filter(vendor=vendor, primary_mapping=True, is_active=True)
            if self.instance:
                primary_qs = primary_qs.exclude(pk=self.instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError('Only one active primary mapping is allowed per vendor.')

        return attrs
