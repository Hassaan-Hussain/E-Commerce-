from django.db.models import Min, Q
from django.db.models import Prefetch
from rest_framework import filters, generics
from rest_framework.permissions import AllowAny, IsAdminUser

from .models import Category, Product, ProductVariant
from .serializers import (
    AdminProductWriteSerializer,
    CategorySerializer,
    ProductDetailSerializer,
    ProductListSerializer,
)


class PublicCategoryListView(generics.ListAPIView):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]


class CategoryDetailView(generics.RetrieveAPIView):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]


class ProductListCreateView(generics.ListCreateAPIView):
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "description"]
    ordering_fields = ["price", "created_at"]
    ordering = ["-created_at"]

    def get_permissions(self):
        return [IsAdminUser() if self.request.method == "POST" else AllowAny()]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return AdminProductWriteSerializer
        return ProductListSerializer

    def get_queryset(self):
        # Public listing stays limited to active products. An explicit status
        # filter is still supported within that public visibility boundary.
        queryset = (
            Product.objects.filter(status=Product.Status.ACTIVE)
            .select_related("category")
            .prefetch_related("images")
            .annotate(price=Min("variants__price", filter=Q(variants__is_active=True)))
        )
        category = self.request.query_params.get("category")
        if category:
            if category.isdigit():
                queryset = queryset.filter(category_id=category)
            else:
                queryset = queryset.filter(category__slug=category)

        status_value = self.request.query_params.get("status")
        if status_value:
            queryset = queryset.filter(status=status_value)
        return queryset


class ProductDetailView(generics.RetrieveUpdateAPIView):
    lookup_field = "slug"

    def get_permissions(self):
        if self.request.method in ("PUT", "PATCH"):
            return [IsAdminUser()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return AdminProductWriteSerializer
        return ProductDetailSerializer

    def get_queryset(self):
        queryset = Product.objects.select_related("category").prefetch_related(
            Prefetch("variants", queryset=ProductVariant.objects.filter(is_active=True)),
            "images",
        )
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            queryset = queryset.filter(status=Product.Status.ACTIVE)
        return queryset
