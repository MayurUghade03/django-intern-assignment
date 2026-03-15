from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.utils import get_object_or_404_message
from .models import Certification
from .serializers import CertificationSerializer


class CertificationListCreateAPIView(APIView):
    @swagger_auto_schema(
        operation_summary='List certifications',
        manual_parameters=[
            openapi.Parameter('is_active', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, description='Filter by active status'),
            openapi.Parameter('course_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter certifications by course id'),
        ],
        responses={200: CertificationSerializer(many=True)},
    )
    def get(self, request):
        queryset = Certification.objects.all()

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=str(is_active).lower() == 'true')

        course_id = request.query_params.get('course_id')
        if course_id:
            queryset = queryset.filter(coursecertificationmapping__course_id=course_id)

        serializer = CertificationSerializer(queryset.distinct(), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary='Create certification',
        request_body=CertificationSerializer,
        responses={201: CertificationSerializer, 400: 'Bad request'},
    )
    def post(self, request):
        serializer = CertificationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CertificationDetailAPIView(APIView):
    @swagger_auto_schema(operation_summary='Retrieve certification', responses={200: CertificationSerializer, 404: 'Not found'})
    def get(self, request, pk):
        certification = get_object_or_404_message(Certification, pk)
        serializer = CertificationSerializer(certification)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(operation_summary='Update certification', request_body=CertificationSerializer, responses={200: CertificationSerializer, 400: 'Bad request', 404: 'Not found'})
    def put(self, request, pk):
        certification = get_object_or_404_message(Certification, pk)
        serializer = CertificationSerializer(certification, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(operation_summary='Partial update certification', request_body=CertificationSerializer, responses={200: CertificationSerializer, 400: 'Bad request', 404: 'Not found'})
    def patch(self, request, pk):
        certification = get_object_or_404_message(Certification, pk)
        serializer = CertificationSerializer(certification, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(operation_summary='Soft delete certification', responses={200: 'Soft deleted', 404: 'Not found'})
    def delete(self, request, pk):
        certification = get_object_or_404_message(Certification, pk)
        certification.is_active = False
        certification.save(update_fields=['is_active', 'updated_at'])
        return Response({'detail': 'Certification deactivated successfully.'}, status=status.HTTP_200_OK)
