from django.contrib.auth import get_user_model
from django.db import models
from django.db.models import Model, CharField, OneToOneField, CASCADE, TextField, ForeignKey, SET_NULL, \
    PositiveIntegerField, \
    DecimalField, DateTimeField, SlugField, BooleanField, JSONField, ImageField

from multiselectfield import MultiSelectField

from app.userx.models import Userx


# Create your models here.




class Shop(Model):
    owner = OneToOneField(Userx, on_delete=CASCADE, related_name='shop')
    name = CharField(max_length=255)
    address = CharField(max_length=255)
    phone = CharField(max_length=255)
    description = TextField(blank=True, null=True)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Category(Model):
    name = CharField(max_length=255)
    slug = SlugField(unique=True)

    def __str__(self):
        return self.name

class Product(Model):
    shop = ForeignKey(Shop, on_delete=CASCADE, related_name='products')
    category = ForeignKey(Category, on_delete=SET_NULL, null=True, blank=True)
    name = CharField(max_length=255)
    year = PositiveIntegerField()
    description = TextField()
    color = CharField(max_length=255, blank=True, null=True)
    model = CharField(max_length=100, blank=True, null=True)
    features = TextField(blank=True, null=True)
    advantages = TextField(blank=True, null=True)
    original_price = DecimalField(max_digits=12, decimal_places=2)
    discount_price = DecimalField(max_digits=12, decimal_places=2)
    warranty = TextField(blank=True, null=True)
    in_stock = BooleanField(default=True)
    quantity = PositiveIntegerField(default=0)
    brand = CharField(max_length=255, blank=True, null=True)
    compatibility = JSONField(default=list, blank=True, null=True)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)


    def __str__(self):
        return self.name

class Attribute(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class AttributeValue(models.Model):
    attribute = models.ForeignKey(Attribute, on_delete=models.CASCADE, related_name="values")
    value = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.attribute.name}: {self.value}"


class ProductVariant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants")
    sku = models.CharField(max_length=50, unique=True)   # stock keeping unit
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    created_at = DateTimeField(auto_now_add=True)

    attributes = models.ManyToManyField(AttributeValue, related_name="variants")

    def __str__(self):
        attrs = ", ".join([str(val) for val in self.attributes.all()])
        return f"{self.product.name} ({attrs})"



class ProductReservation(Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("cancelled", "Cancelled"),
    ]
    product = ForeignKey(Product, on_delete=CASCADE, related_name='reservations')
    client = ForeignKey(Userx, on_delete=CASCADE, related_name='product_reservations')
    status = CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.client} {self.product} ({self.status})"

class ProductImage(Model):
    product = ForeignKey(Product, on_delete=CASCADE, related_name="images")
    image = ImageField(upload_to="product_images/%Y/%m/%d/")
    created_at = DateTimeField(auto_now_add=True)
    is_active = BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.product.name} - Image {self.id}"

    @property
    def image_url(self):
        """Get the full URL for the image"""
        if self.image:
            return self.image.url
        return None
