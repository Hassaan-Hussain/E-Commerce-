from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalog.models import ProductVariant
from .models import Cart, CartItem
from .serializers import CartItemSerializer

def find_cart(request):
    if request.user.is_authenticated:
        return Cart.objects.filter(user=request.user).first()
    session_key = request.session.session_key
    if not session_key:
        return None
    return Cart.objects.filter(session_key=session_key).first()

def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart
    if not request.session.session_key:
        request.session.create()
    cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key)
    return cart


class CartView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        cart = find_cart(request)
        if cart is None:
            return Response({"items": [], "subtotal": 0})
        items = list(cart.items.select_related("variant", "variant__product").all())
        data = CartItemSerializer(items, many=True).data
        subtotal = sum((item.subtotal for item in items), start=0)
        return Response({"items": data, "subtotal": subtotal})


class CartItemAddView(APIView):
    permission_classes = [AllowAny]

    @transaction.atomic
    def post(self, request):
        cart = get_or_create_cart(request)
        variant_id = request.data.get("variant_id")
        try:
            requested = int(request.data.get("quantity", 1))
        except (TypeError, ValueError):
            return Response({"quantity": ["Enter a whole number."]}, status=status.HTTP_400_BAD_REQUEST)
        if requested < 1:
            return Response({"quantity": ["Quantity must be at least 1."]}, status=status.HTTP_400_BAD_REQUEST)

        variant = get_object_or_404(
            ProductVariant.objects.select_for_update().select_related("product"),
            pk=variant_id, is_active=True, product__status="active",
        )
        if requested > variant.stock:
            return Response({"quantity": ["Requested quantity exceeds available stock."]}, status=status.HTTP_400_BAD_REQUEST)
        item, created = CartItem.objects.select_for_update().get_or_create(
            cart=cart, variant=variant, defaults={"quantity": requested}
        )
        if not created:
            item.quantity = requested
            item.save(update_fields=["quantity"])
        return Response(CartItemSerializer(item).data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class CartItemDetailView(APIView):
    permission_classes = [AllowAny]

    def delete(self, request, pk):
        item = get_object_or_404(get_or_create_cart(request).items, pk=pk)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
