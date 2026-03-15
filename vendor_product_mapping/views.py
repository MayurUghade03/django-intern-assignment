from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.utils import get_object_or_404_message

from .models import VendorProductMapping
from .serializers import VendorProductMappingSerializer


class VendorProductMappingListCreateAPIView(APIView):
    @swagger_auto_schema(
        operation_summary='List vendor-product mappings',
        manual_parameters=[
            openapi.Parameter('vendor_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter by vendor id'),
            openapi.Parameter('product_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter by product id'),
            openapi.Parameter('is_active', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, description='Filter by active status'),
            openapi.Parameter('primary_mapping', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, description='Filter by primary mapping flag'),
        ],
        responses={200: VendorProductMappingSerializer(many=True)},
    )
    def get(self, request):
        queryset = VendorProductMapping.objects.select_related('vendor', 'product').all()

        vendor_id = request.query_params.get('vendor_id')
        if vendor_id:
            queryset = queryset.filter(vendor_id=vendor_id)

        product_id = request.query_params.get('product_id')
        if product_id:
            queryset = queryset.filter(product_id=product_id)

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=str(is_active).lower() == 'true')

        primary_mapping = request.query_params.get('primary_mapping')
        if primary_mapping is not None:
            queryset = queryset.filter(primary_mapping=str(primary_mapping).lower() == 'true')

        serializer = VendorProductMappingSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary='Create vendor-product mapping',
        request_body=VendorProductMappingSerializer,
        responses={201: VendorProductMappingSerializer, 400: 'Bad request'},
    )
    def post(self, request):
        serializer = VendorProductMappingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class VendorProductMappingDetailAPIView(APIView):
    @swagger_auto_schema(operation_summary='Retrieve vendor-product mapping', responses={200: VendorProductMappingSerializer, 404: 'Not found'})
    def get(self, request, pk):
        mapping = get_object_or_404_message(VendorProductMapping, pk)
        serializer = VendorProductMappingSerializer(mapping)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(operation_summary='Update vendor-product mapping', request_body=VendorProductMappingSerializer, responses={200: VendorProductMappingSerializer, 400: 'Bad request', 404: 'Not found'})
    def put(self, request, pk):
        mapping = get_object_or_404_message(VendorProductMapping, pk)
        serializer = VendorProductMappingSerializer(mapping, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(operation_summary='Partial update vendor-product mapping', request_body=VendorProductMappingSerializer, responses={200: VendorProductMappingSerializer, 400: 'Bad request', 404: 'Not found'})
    def patch(self, request, pk):
        mapping = get_object_or_404_message(VendorProductMapping, pk)
        serializer = VendorProductMappingSerializer(mapping, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(operation_summary='Soft delete vendor-product mapping', responses={200: 'Soft deleted', 404: 'Not found'})
    def delete(self, request, pk):
        mapping = get_object_or_404_message(VendorProductMapping, pk)
        mapping.is_active = False
        mapping.save(update_fields=['is_active', 'updated_at'])
        return Response({'detail': 'Vendor-product mapping deactivated successfully.'}, status=status.HTTP_200_OK)
