from django.db import models

from common.models import TimeStampedActiveModel
from product.models import Product
from vendor.models import Vendor


class VendorProductMapping(TimeStampedActiveModel):
    vendor = models.ForeignKey(Vendor, on_delete=models.PROTECT)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    primary_mapping = models.BooleanField(default=False)

    class Meta:
        db_table = 'vendor_product_mapping'
        ordering = ['id']
        constraints = [
            models.UniqueConstraint(fields=['vendor', 'product'], name='uq_vendor_product_mapping'),
        ]

    def __str__(self):
        return f'{self.vendor_id} -> {self.product_id}'
