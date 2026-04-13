from django.db import models
from django.contrib.auth.models import User
import secrets

# Create your models here.
class OTPToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otp_tokens')
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.otp}"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=20, unique=True)
    
    def __str__(self):
        return self.user.username

class Category(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    
    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name

class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=1)
    
    # Die-cast specific fields
    scale = models.CharField(max_length=50, help_text="e.g. 1:18, 1:64")
    manufacturer = models.CharField(max_length=100)
    material = models.CharField(max_length=100, default="Die-cast Metal")
    
    # We will use image URL for simplicity in this project
    image_url = models.URLField(max_length=500, blank=True, null=True)
    
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


from django.db import models
from django.contrib.auth.models import User


class Order(models.Model):
    # Status choices for better tracking
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Paid', 'Paid'),
        ('Failed', 'Failed'),
    )

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    # Updated paid logic to use status for more granularity
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')
    paid = models.BooleanField(default=False)

    # --- Razorpay Specific Fields ---
    # This is created BEFORE the payment starts
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True, db_index=True)

    # This is generated AFTER the payment is successful
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)

    # This is used to verify the authenticity of the transaction
    razorpay_signature = models.CharField(max_length=200, blank=True, null=True)
    # --------------------------------
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    # Basic shipping info
    first_name = models.CharField(max_length=50, default="")
    last_name = models.CharField(max_length=50, default="")
    email = models.EmailField(default="")
    phone = models.CharField(max_length=20, default="")
    address = models.CharField(max_length=250, default="")
    city = models.CharField(max_length=100, default="")

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f'Order {self.id} - {self.status}'

    def get_total_cost(self):
        # Using decimal to avoid floating point issues in e-commerce
        return sum(item.get_cost() for item in self.items.all())

    def get_razorpay_amount(self):
        """
        Razorpay expects the amount in paise (e.g., ₹500.00 = 50000)
        """
        return int(self.get_total_cost() * 100)



class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name='order_items', on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return str(self.id)

    def get_cost(self):
        return self.price * self.quantity
