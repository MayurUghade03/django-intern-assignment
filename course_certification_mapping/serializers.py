from rest_framework import serializers

from certification.models import Certification
from certification.serializers import CertificationSerializer
from course.models import Course
from course.serializers import CourseSerializer

from .models import CourseCertificationMapping


class CourseCertificationMappingSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)
    certification = CertificationSerializer(read_only=True)
    course_id = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all(), source='course', write_only=True)
    certification_id = serializers.PrimaryKeyRelatedField(queryset=Certification.objects.all(), source='certification', write_only=True)

    class Meta:
        model = CourseCertificationMapping
        fields = [
            'id',
            'course',
            'certification',
            'course_id',
            'certification_id',
            'primary_mapping',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        course = attrs.get('course', getattr(self.instance, 'course', None))
        certification = attrs.get('certification', getattr(self.instance, 'certification', None))
        primary_mapping = attrs.get('primary_mapping', getattr(self.instance, 'primary_mapping', False))
        is_active = attrs.get('is_active', getattr(self.instance, 'is_active', True))

        if not course or not certification:
            raise serializers.ValidationError('Both course_id and certification_id are required.')

        duplicate_qs = CourseCertificationMapping.objects.filter(course=course, certification=certification)
        if self.instance:
            duplicate_qs = duplicate_qs.exclude(pk=self.instance.pk)
        if duplicate_qs.exists():
            raise serializers.ValidationError('Duplicate mapping is not allowed for the same course and certification.')

        if primary_mapping and is_active:
            primary_qs = CourseCertificationMapping.objects.filter(course=course, primary_mapping=True, is_active=True)
            if self.instance:
                primary_qs = primary_qs.exclude(pk=self.instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError('Only one active primary mapping is allowed per course.')

        return attrs
