from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.utils import get_object_or_404_message
from .models import Course
from .serializers import CourseSerializer


class CourseListCreateAPIView(APIView):
    @swagger_auto_schema(
        operation_summary='List courses',
        manual_parameters=[
            openapi.Parameter('is_active', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, description='Filter by active status'),
            openapi.Parameter('product_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter courses by product id'),
        ],
        responses={200: CourseSerializer(many=True)},
    )
    def get(self, request):
        queryset = Course.objects.all()

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=str(is_active).lower() == 'true')

        if product_id := request.query_params.get('product_id'):
            queryset = queryset.filter(productcoursemapping__product_id=product_id)

        serializer = CourseSerializer(queryset.distinct(), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary='Create course',
        request_body=CourseSerializer,
        responses={201: CourseSerializer, 400: 'Bad request'},
    )
    def post(self, request):
        serializer = CourseSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CourseDetailAPIView(APIView):
    @swagger_auto_schema(operation_summary='Retrieve course', responses={200: CourseSerializer, 404: 'Not found'})
    def get(self, request, pk):
        course = get_object_or_404_message(Course, pk)
        serializer = CourseSerializer(course)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(operation_summary='Update course', request_body=CourseSerializer, responses={200: CourseSerializer, 400: 'Bad request', 404: 'Not found'})
    def put(self, request, pk):
        course = get_object_or_404_message(Course, pk)
        serializer = CourseSerializer(course, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(operation_summary='Partial update course', request_body=CourseSerializer, responses={200: CourseSerializer, 400: 'Bad request', 404: 'Not found'})
    def patch(self, request, pk):
        course = get_object_or_404_message(Course, pk)
        serializer = CourseSerializer(course, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(operation_summary='Soft delete course', responses={200: 'Soft deleted', 404: 'Not found'})
    def delete(self, request, pk):
        course = get_object_or_404_message(Course, pk)
        course.is_active = False
        course.save(update_fields=['is_active', 'updated_at'])
        return Response({'detail': 'Course deactivated successfully.'}, status=status.HTTP_200_OK)
