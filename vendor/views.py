from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.utils import get_object_or_404_message
from .models import Vendor
from .serializers import VendorSerializer


class VendorListCreateAPIView(APIView):
    @swagger_auto_schema(
        operation_summary='List vendors',
        manual_parameters=[
            openapi.Parameter('is_active', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, description='Filter by active status'),
            openapi.Parameter('product_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter vendors by related product id'),
        ],
        responses={200: VendorSerializer(many=True)},
    )
    def get(self, request):
        queryset = Vendor.objects.all()

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=str(is_active).lower() == 'true')

        if product_id := request.query_params.get('product_id'):
            queryset = queryset.filter(vendorproductmapping__product_id=product_id)

        serializer = VendorSerializer(queryset.distinct(), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary='Create vendor',
        request_body=VendorSerializer,
        responses={201: VendorSerializer, 400: 'Bad request'},
    )
    def post(self, request):
        serializer = VendorSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class VendorDetailAPIView(APIView):
    @swagger_auto_schema(operation_summary='Retrieve vendor', responses={200: VendorSerializer, 404: 'Not found'})
    def get(self, request, pk):
        vendor = get_object_or_404_message(Vendor, pk)
        serializer = VendorSerializer(vendor)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(operation_summary='Update vendor', request_body=VendorSerializer, responses={200: VendorSerializer, 400: 'Bad request', 404: 'Not found'})
    def put(self, request, pk):
        vendor = get_object_or_404_message(Vendor, pk)
        serializer = VendorSerializer(vendor, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(operation_summary='Partial update vendor', request_body=VendorSerializer, responses={200: VendorSerializer, 400: 'Bad request', 404: 'Not found'})
    def patch(self, request, pk):
        vendor = get_object_or_404_message(Vendor, pk)
        serializer = VendorSerializer(vendor, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(operation_summary='Soft delete vendor', responses={200: 'Soft deleted', 404: 'Not found'})
    def delete(self, request, pk):
        vendor = get_object_or_404_message(Vendor, pk)
        vendor.is_active = False
        vendor.save(update_fields=['is_active', 'updated_at'])
        return Response({'detail': 'Vendor deactivated successfully.'}, status=status.HTTP_200_OK)
