from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.utils import get_object_or_404_message

from .models import CourseCertificationMapping
from .serializers import CourseCertificationMappingSerializer


class CourseCertificationMappingListCreateAPIView(APIView):
    @swagger_auto_schema(
        operation_summary='List course-certification mappings',
        manual_parameters=[
            openapi.Parameter('course_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter by course id'),
            openapi.Parameter('certification_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter by certification id'),
            openapi.Parameter('is_active', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, description='Filter by active status'),
            openapi.Parameter('primary_mapping', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, description='Filter by primary mapping flag'),
        ],
        responses={200: CourseCertificationMappingSerializer(many=True)},
    )
    def get(self, request):
        queryset = CourseCertificationMapping.objects.select_related('course', 'certification').all()

        if course_id := request.query_params.get('course_id'):
            queryset = queryset.filter(course_id=course_id)

        if certification_id := request.query_params.get('certification_id'):
            queryset = queryset.filter(certification_id=certification_id)

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=str(is_active).lower() == 'true')

        primary_mapping = request.query_params.get('primary_mapping')
        if primary_mapping is not None:
            queryset = queryset.filter(primary_mapping=str(primary_mapping).lower() == 'true')

        serializer = CourseCertificationMappingSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary='Create course-certification mapping',
        request_body=CourseCertificationMappingSerializer,
        responses={201: CourseCertificationMappingSerializer, 400: 'Bad request'},
    )
    def post(self, request):
        serializer = CourseCertificationMappingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CourseCertificationMappingDetailAPIView(APIView):
    @swagger_auto_schema(operation_summary='Retrieve course-certification mapping', responses={200: CourseCertificationMappingSerializer, 404: 'Not found'})
    def get(self, request, pk):
        mapping = get_object_or_404_message(CourseCertificationMapping, pk)
        serializer = CourseCertificationMappingSerializer(mapping)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(operation_summary='Update course-certification mapping', request_body=CourseCertificationMappingSerializer, responses={200: CourseCertificationMappingSerializer, 400: 'Bad request', 404: 'Not found'})
    def put(self, request, pk):
        mapping = get_object_or_404_message(CourseCertificationMapping, pk)
        serializer = CourseCertificationMappingSerializer(mapping, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(operation_summary='Partial update course-certification mapping', request_body=CourseCertificationMappingSerializer, responses={200: CourseCertificationMappingSerializer, 400: 'Bad request', 404: 'Not found'})
    def patch(self, request, pk):
        mapping = get_object_or_404_message(CourseCertificationMapping, pk)
        serializer = CourseCertificationMappingSerializer(mapping, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(operation_summary='Soft delete course-certification mapping', responses={200: 'Soft deleted', 404: 'Not found'})
    def delete(self, request, pk):
        mapping = get_object_or_404_message(CourseCertificationMapping, pk)
        mapping.is_active = False
        mapping.save(update_fields=['is_active', 'updated_at'])
        return Response({'detail': 'Course-certification mapping deactivated successfully.'}, status=status.HTTP_200_OK)
