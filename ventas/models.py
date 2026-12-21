from django.db import models

from core.models import Cliente, Estado, Producto


class Pedido(models.Model):
    # RESTRICT: no se puede borrar un cliente con pedidos, son histórico de ventas y facturas
    cliente = models.ForeignKey(Cliente, on_delete=models.RESTRICT, related_name='pedidos')
    # RESTRICT: no se puede borrar un estado que usan pedidos
    estado = models.ForeignKey(Estado, on_delete=models.RESTRICT, related_name='pedidos')
    fecha = models.DateField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f'Pedido {self.id}'

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total__gte=0),
                name='pedido_total_no_negativo',
            ),
        ]


class LineaPedido(models.Model):
    # CASCADE: una línea no tiene sentido sin su pedido, al borrarlo se borran sus líneas
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='lineas')
    # RESTRICT: no se puede borrar un producto ya vendido, se perdería el histórico de lo vendido
    producto = models.ForeignKey(Producto, on_delete=models.RESTRICT, related_name='lineas')
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    iva = models.DecimalField(max_digits=4, decimal_places=2)

    def __str__(self):
        return f'{self.cantidad} x {self.producto}'

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(cantidad__gt=0),
                name='linea_cantidad_mayor_que_cero',
            ),
        ]
