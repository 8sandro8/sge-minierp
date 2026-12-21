from django.contrib import admin

from .models import LineaPedido, Pedido


class LineaPedidoInline(admin.TabularInline):
    model = LineaPedido


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ['id', 'cliente', 'estado', 'fecha', 'total']
    search_fields = ['cliente__nombre']
    ordering = ['-id']
    inlines = [LineaPedidoInline]


@admin.register(LineaPedido)
class LineaPedidoAdmin(admin.ModelAdmin):
    list_display = ['pedido', 'producto', 'cantidad']
    ordering = ['pedido']
