from django.db import models

from common.models import TimeStampedActiveModel
from course.models import Course
from product.models import Product


class ProductCourseMapping(TimeStampedActiveModel):
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    course = models.ForeignKey(Course, on_delete=models.PROTECT)
    primary_mapping = models.BooleanField(default=False)

    class Meta:
        db_table = 'product_course_mapping'
        ordering = ['id']
        constraints = [
            models.UniqueConstraint(fields=['product', 'course'], name='uq_product_course_mapping'),
        ]

    def __str__(self):
        return f'{self.product_id} -> {self.course_id}'
