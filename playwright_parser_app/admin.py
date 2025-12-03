from django.contrib import admin
from playwright_parser_app.models import ProductCharacteristic, Product, ProductPhoto

# Register your models here.
admin.site.register(ProductCharacteristic)
admin.site.register(Product)
admin.site.register(ProductPhoto)
