from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from apps.accounts.models import User

#   ROLE_CHOICES = (
 #       ('admin', 'Admin'),
  #      ('retail', 'Retail Customer'),
   #)
    #role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='retail')
    #phone_number = models.CharField(max_length=20, blank=True, null=True)
    #business_name = models.CharField(max_length=255, blank=True, null=True)
    #wholesale_approved = models.BooleanField(default=False)
#
 #   def __str__(self):
  #      return self.username


class Product(models.Model):
    sku = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=128, blank=True)
    unit_price_retail = models.DecimalField(max_digits=12, decimal_places=2)
    unit_price_wholesale = models.DecimalField(max_digits=12, decimal_places=2)
    current_stock = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.sku})"


class StockSnapshot(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='snapshots')
    date = models.DateField(default=timezone.localdate)
    quantity = models.IntegerField()

    class Meta:
        unique_together = ('product', 'date')


class Order(models.Model):
    ORDER_TYPE = (
        ('retail', 'Retail'),
        ('wholesale', 'Wholesale'),
    )
    STATUS = (
        ('pending', 'Pending'),
        ('reserved', 'Reserved'),
        ('pending_payment', 'Pending Payment'),
        ('pending_verification', 'Pending Verification'),
        ('verified', 'Verified'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    )

    customer = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    order_type = models.CharField(max_length=20, choices=ORDER_TYPE)
    status = models.CharField(max_length=30, choices=STATUS, default='pending')
    customer_name_for_receipt = models.CharField(max_length=255, blank=True, null=True)
    business_name = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    location_text = models.TextField(blank=True, null=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order #{self.id} ({self.order_type}) - {self.status}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    qty = models.IntegerField()

    @property
    def line_total(self):
        return self.unit_price * self.qty


class Payment(models.Model):
    PROVIDER = (
        ('mtn', 'MTN MoMo'),
        ('airtel', 'Airtel Money'),
        ('cash', 'Cash'),
    )
    STATUS = (
        ('initiated', 'Initiated'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    )
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payments')
    provider = models.CharField(max_length=20, choices=PROVIDER)
    provider_reference = models.CharField(max_length=255, blank=True, null=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS, default='initiated')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment {self.provider} for order {self.order_id} - {self.status}"


class AdminNotification(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    order_type = models.CharField(max_length=20)
    message = models.TextField()
    delivered = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notif for order {self.order_id} - {self.order_type}"
