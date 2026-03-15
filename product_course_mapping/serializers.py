from rest_framework import serializers

from course.models import Course
from course.serializers import CourseSerializer
from product.models import Product
from product.serializers import ProductSerializer

from .models import ProductCourseMapping


class ProductCourseMappingSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    course = CourseSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), source='product', write_only=True)
    course_id = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all(), source='course', write_only=True)

    class Meta:
        model = ProductCourseMapping
        fields = [
            'id',
            'product',
            'course',
            'product_id',
            'course_id',
            'primary_mapping',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        product = attrs.get('product', getattr(self.instance, 'product', None))
        course = attrs.get('course', getattr(self.instance, 'course', None))
        primary_mapping = attrs.get('primary_mapping', getattr(self.instance, 'primary_mapping', False))
        is_active = attrs.get('is_active', getattr(self.instance, 'is_active', True))

        if not product or not course:
            raise serializers.ValidationError('Both product_id and course_id are required.')

        duplicate_qs = ProductCourseMapping.objects.filter(product=product, course=course)
        if self.instance:
            duplicate_qs = duplicate_qs.exclude(pk=self.instance.pk)
        if duplicate_qs.exists():
            raise serializers.ValidationError('Duplicate mapping is not allowed for the same product and course.')

        if primary_mapping and is_active:
            primary_qs = ProductCourseMapping.objects.filter(product=product, primary_mapping=True, is_active=True)
            if self.instance:
                primary_qs = primary_qs.exclude(pk=self.instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError('Only one active primary mapping is allowed per product.')

        return attrs
