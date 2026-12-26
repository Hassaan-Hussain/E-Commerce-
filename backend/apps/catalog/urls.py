from django.urls import path

from .views import (
    CategoryDetailView,
    PublicCategoryListView,
    ProductDetailView,
    ProductListCreateView,
)

urlpatterns = [
    path("catalog/categories/", PublicCategoryListView.as_view(), name="category-list"),
    path("catalog/categories/<int:pk>/", CategoryDetailView.as_view(), name="category-detail"),
    path("catalog/products/", ProductListCreateView.as_view(), name="product-list"),
    path("catalog/products/<slug:slug>/", ProductDetailView.as_view(), name="product-detail"),
]
