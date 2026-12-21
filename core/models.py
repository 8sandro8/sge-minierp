from django.db import models

ESTADOS = [
    ('BORRADOR', 'Borrador'),
    ('CONFIRMADO', 'Confirmado'),
    ('FACTURADO', 'Facturado'),
    ('COBRADO', 'Cobrado'),
]


class Cliente(models.Model):
    nombre = models.CharField(max_length=100)
    nif = models.CharField(max_length=30, unique=True)
    email = models.EmailField(unique=True)
    direccion = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    sku = models.CharField(max_length=30, unique=True)
    nombre = models.CharField(max_length=100)
    precio_base = models.DecimalField(max_digits=10, decimal_places=2)
    iva = models.DecimalField(max_digits=4, decimal_places=2)

    def __str__(self):
        return self.nombre

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(precio_base__gt=0),
                name='producto_precio_base_positivo',
            ),
        ]


class Estado(models.Model):
    nombre = models.CharField(max_length=20, unique=True, choices=ESTADOS)

    def __str__(self):
        return self.nombre
