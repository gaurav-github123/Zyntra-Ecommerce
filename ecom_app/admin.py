from django.contrib import admin
from .models import category, Product, Order

# Register your models here.

admin.site.register(category)
admin.site.register(Product)
admin.site.register(Order)