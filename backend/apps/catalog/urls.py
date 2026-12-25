from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    PublicCategoryListView,
    PublicProductListView,
    PublicProductDetailView,
    AdminProductViewSet,
)

router = DefaultRouter()
router.register(r"admin/products", AdminProductViewSet, basename="admin-products")

urlpatterns = [
    path("catalog/categories/", PublicCategoryListView.as_view(), name="category-list"),
    path("catalog/products/", PublicProductListView.as_view(), name="product-list"),
    path("catalog/products/<int:pk>/", PublicProductDetailView.as_view(), name="product-detail"),
    path("", include(router.urls)),
]
