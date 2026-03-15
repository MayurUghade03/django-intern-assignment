from django.contrib import admin

from .models import ProductCourseMapping


@admin.register(ProductCourseMapping)
class ProductCourseMappingAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'course', 'primary_mapping', 'is_active', 'created_at', 'updated_at')
    search_fields = ('product__name', 'course__name', 'product__code', 'course__code')
    list_filter = ('primary_mapping', 'is_active')
