from django.db import models
from django.utils import timezone

class Product (models.Model):
    name = models.CharField( max_length=255)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    
    def __str__(self)-> str:
        return f"{self.name} (stock={self.stock})"
    
class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING"
        FULFILLED = "FULFILLED"
        CANCELLED = "CANCELLED"

    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(default=timezone.now)

    @property
    def total(self):
        return sum((i.quantity * i.unit_price) for i in self.items.all())

    def __str__(self) -> str:
        return f"Order#{self.id} [{self.status}]"
    
class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)  # snapshot

    @property
    def line_total(self):
        return self.quantity * self.unit_price 