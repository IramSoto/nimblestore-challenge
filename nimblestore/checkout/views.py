from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction

from .models import Order, Product
from .serializers import (
    OrderCreateSerializer,
    OrderSerializer,
    ProductSerializer,
)
from .services import cancel_order


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by("id")
    serializer_class = ProductSerializer


class OrderViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Order.objects.prefetch_related("items__product").all().order_by("-id")

    def get_serializer_class(self):
        if self.action == "create":
            return OrderCreateSerializer
        return OrderSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = cancel_order(int(pk))
        return Response(OrderSerializer(order).data, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=["post"])
    def fulfill(self, request, pk=None):

        order = self.get_object()

        with transaction.atomic():
            # Lock row to avoid race with cancel/fulfill at same time
            order = type(order).objects.select_for_update().get(pk=order.pk)

            if order.status != order.Status.PENDING:
                return Response(
                    {"detail": f"Only PENDING orders can be fulfilled. Current status: {order.status}"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            order.status = order.Status.FULFILLED
            order.save(update_fields=["status"])

        serializer = self.get_serializer(order)
        return Response(serializer.data, status=status.HTTP_200_OK)