from django.urls import path
from .views import (
    PublicCategoryListView,
)


urlpatterns = [
    path("categories/", PublicCategoryListView.as_view(), name="category-list"),
]