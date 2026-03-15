from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.utils import get_object_or_404_message
from .models import Product
from .serializers import ProductSerializer


class ProductListCreateAPIView(APIView):
    @swagger_auto_schema(
        operation_summary='List products',
        manual_parameters=[
            openapi.Parameter('is_active', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, description='Filter by active status'),
            openapi.Parameter('vendor_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter products by vendor id'),
        ],
        responses={200: ProductSerializer(many=True)},
    )
    def get(self, request):
        queryset = Product.objects.all()

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=str(is_active).lower() == 'true')

        if vendor_id := request.query_params.get('vendor_id'):
            queryset = queryset.filter(vendorproductmapping__vendor_id=vendor_id)

        serializer = ProductSerializer(queryset.distinct(), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary='Create product',
        request_body=ProductSerializer,
        responses={201: ProductSerializer, 400: 'Bad request'},
    )
    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProductDetailAPIView(APIView):
    @swagger_auto_schema(operation_summary='Retrieve product', responses={200: ProductSerializer, 404: 'Not found'})
    def get(self, request, pk):
        product = get_object_or_404_message(Product, pk)
        serializer = ProductSerializer(product)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(operation_summary='Update product', request_body=ProductSerializer, responses={200: ProductSerializer, 400: 'Bad request', 404: 'Not found'})
    def put(self, request, pk):
        product = get_object_or_404_message(Product, pk)
        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(operation_summary='Partial update product', request_body=ProductSerializer, responses={200: ProductSerializer, 400: 'Bad request', 404: 'Not found'})
    def patch(self, request, pk):
        product = get_object_or_404_message(Product, pk)
        serializer = ProductSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(operation_summary='Soft delete product', responses={200: 'Soft deleted', 404: 'Not found'})
    def delete(self, request, pk):
        product = get_object_or_404_message(Product, pk)
        product.is_active = False
        product.save(update_fields=['is_active', 'updated_at'])
        return Response({'detail': 'Product deactivated successfully.'}, status=status.HTTP_200_OK)
