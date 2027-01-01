from rest_framework import serializers

from apps.catalog.models import ProductVariant
from apps.catalog.serializers import ProductVariantSerializer
from .models import CartItem


class CartItemSerializer(serializers.ModelSerializer):
    variant = ProductVariantSerializer(read_only=True)
    variant_id = serializers.PrimaryKeyRelatedField(
        queryset=ProductVariant.objects.filter(is_active=True, product__status="active"),
        source="variant", write_only=True,
    )
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = CartItem
        fields = ["id", "variant", "variant_id", "quantity", "subtotal"]

    def validate_quantity(self, value):
        variant = self.initial_data.get("variant_id")
        if variant:
            instance = ProductVariant.objects.filter(pk=variant, is_active=True).first()
            if instance and value > instance.stock:
                raise serializers.ValidationError("Requested quantity exceeds available stock.")
        return value
