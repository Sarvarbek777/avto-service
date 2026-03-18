from django.shortcuts import render
from drf_spectacular.utils import extend_schema

# Create your views here.
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Shop, Product, ProductReservation
from .serializers import ShopSerializer, ProductSerializer, ProductReservationSerializer


# ---- SHOP ----
@extend_schema(tags=["Shop"])
class ShopCreateView(generics.CreateAPIView):
    serializer_class = ShopSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


@extend_schema(tags=["Shop"])
class ShopUpdateView(generics.UpdateAPIView):
    queryset = Shop.objects.all()
    serializer_class = ShopSerializer
    permission_classes = [permissions.IsAuthenticated]


@extend_schema(tags=["MYShop"])
class MyShopView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            shop = request.user.shop
            serializer = ShopSerializer(shop)
            return Response(serializer.data)
        except Shop.DoesNotExist:
            return Response({"detail": "Do‘kon topilmadi"}, status=status.HTTP_404_NOT_FOUND)


# ---- PRODUCT ----
@extend_schema(tags=["Products"])
class ProductCreateView(generics.CreateAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(shop=self.request.user.shop)


@extend_schema(tags=["Products"])
class ProductUpdateView(generics.UpdateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]


@extend_schema(tags=["Products"])
class ProductDeleteView(generics.DestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]


@extend_schema(tags=["Products"])
class MyProductsView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if not hasattr(user, "shop"):
            return Product.objects.none()
        return Product.objects.filter(shop=user.shop)


@extend_schema(tags=["Reservations"])
# ---- RESERVATION ----
class MyReservationsView(generics.ListAPIView):
    serializer_class = ProductReservationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ProductReservation.objects.filter(product__shop=self.request.user.shop)


@extend_schema(tags=["Reservations"])
class ReservationStatusUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        try:
            reservation = ProductReservation.objects.get(pk=pk, product__shop=request.user.shop)
            status_value = request.data.get("status")
            if status_value not in dict(ProductReservation.STATUS_CHOICES):
                return Response({"detail": "Noto‘g‘ri status"}, status=status.HTTP_400_BAD_REQUEST)

            reservation.status = status_value
            reservation.save()
            return Response({"id": reservation.id, "status": reservation.status})
        except ProductReservation.DoesNotExist:
            return Response({"detail": "Bron topilmadi"}, status=status.HTTP_404_NOT_FOUND)
