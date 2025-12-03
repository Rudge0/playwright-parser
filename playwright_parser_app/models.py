from django.db import models


class Product(models.Model):
    # Main info about product
    name = models.CharField(max_length=255)
    color = models.CharField(max_length=100, null=True, blank=True)
    memory = models.CharField(max_length=100, null=True, blank=True)
    brand = models.CharField(max_length=100, null=True, blank=True)

    # Prices
    price_regular = models.CharField(max_length=50)
    price_discount = models.CharField(max_length=50, null=True, blank=True)

    # Product cone
    product_code = models.CharField(max_length=100)

    # Reviews amount
    reviews_count = models.CharField(max_length=50, null=True, blank=True)

    # Screen
    screen_diagonal = models.CharField(max_length=50, null=True, blank=True)
    screen_resolution = models.CharField(max_length=50, null=True, blank=True)

    def __str__(self):
        return self.name


class ProductPhoto(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="photos")
    url = models.URLField()

    def __str__(self):
        return f"Photo for {self.product.name}"


class ProductCharacteristic(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="characteristics")
    name = models.CharField(max_length=200)
    value = models.TextField()

    def __str__(self):
        return f"{self.name}: {self.value}"
