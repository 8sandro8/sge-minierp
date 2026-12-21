from django.contrib import admin

from .models import Cliente, Estado, Producto


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'nif', 'email']
    search_fields = ['nombre', 'nif', 'email']
    ordering = ['nombre']


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['sku', 'nombre', 'precio_base', 'iva']
    search_fields = ['sku', 'nombre']
    ordering = ['nombre']


@admin.register(Estado)
class EstadoAdmin(admin.ModelAdmin):
    list_display = ['nombre']
    ordering = ['nombre']
