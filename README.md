# MiniERP – Actividad de aprendizaje 1 (Sistemas de Gestión Empresarial)

Base de un MiniERP de comercio electrónico hecha con Django. En esta primera entrega se define el modelo de datos (clientes, productos, pedidos) y se registra en el panel de administración. El proyecto se llama `minierp` y tiene dos apps:

- `core`: los datos maestros (Cliente, Producto, Estado).
- `ventas`: los datos transaccionales (Pedido, LineaPedido).

## 1. Justificación del modelo

### Datos maestros y transaccionales

| Entidad | Tipo | App | Por qué |
|---|---|---|---|
| Cliente | Maestro | `core` | Existe antes de vender y se reutiliza en muchos pedidos. Sus datos (nombre, NIF, email) cambian poco. |
| Producto | Maestro | `core` | Es el catálogo: está antes de cualquier venta y aparece en muchas líneas de pedido. |
| Estado | Maestro | `core` | Es una lista fija de valores (BORRADOR, CONFIRMADO, FACTURADO, COBRADO) que se reutiliza en todos los pedidos. |
| Pedido | Transaccional | `ventas` | Nace de una operación concreta, una compra de un cliente en una fecha, y cambia de estado con el tiempo. |
| LineaPedido | Transaccional | `ventas` | Es el detalle de cada compra: qué producto, cuántas unidades y a qué precio se vendió. |

### Relaciones y cardinalidades

Todas las relaciones son de uno a muchos (1:N). La clave foránea (FK) siempre está en la tabla del lado "muchos".

- Un Cliente tiene N Pedidos (`Pedido.cliente`). Un pedido es de un solo cliente.
- Un Estado está en N Pedidos (`Pedido.estado`). Un pedido tiene un solo estado en cada momento.
- Un Pedido tiene N Líneas (`LineaPedido.pedido`). Una línea pertenece a un solo pedido.
- Un Producto está en N Líneas (`LineaPedido.producto`). Una línea es de un solo producto.

Entre Pedido y Producto hay una relación de muchos a muchos (un pedido lleva varios productos y un producto está en varios pedidos). Se resuelve con la tabla intermedia LineaPedido, que además guarda la cantidad y el precio.

### Claves

- **Clave primaria subrogada:** todas las tablas usan un `id` autonumérico que genera Django. No se usa ningún dato personal o de negocio como clave primaria porque puede cambiar o repetirse, y porque el NIF es un dato personal.
- **Claves naturales con UNIQUE:** `nif` y `email` en Cliente, `sku` en Producto y `nombre` en Estado no se pueden repetir. Así se identifica a un cliente o un producto por su dato real sin usarlo como clave.

### Política de borrado (ON DELETE)

| Relación | Política | Por qué |
|---|---|---|
| Pedido → Cliente | RESTRICT | No se puede borrar un cliente que tiene pedidos. Los pedidos son histórico de ventas y facturas y no pueden quedarse sin cliente. |
| LineaPedido → Pedido | CASCADE | Una línea no tiene sentido sin su pedido. Al borrar el pedido se borran sus líneas. |
| LineaPedido → Producto | RESTRICT | No se puede borrar un producto que ya se ha vendido, porque se perdería el histórico de lo vendido (devoluciones, garantías). Si se deja de vender, se retira del catálogo sin borrarlo. |
| Pedido → Estado | RESTRICT | No se puede borrar un estado que usan pedidos. |

### Restricciones en la base de datos

- **CHECK:** la cantidad de una línea de pedido tiene que ser mayor que 0 (`cantidad > 0`). Lo comprueba la propia base de datos, no solo el código. Con el mismo sistema (`Meta.constraints`) hay otros dos: el total de un pedido no puede ser negativo (`total >= 0`) y el precio base de un producto tiene que ser mayor que 0 (`precio_base > 0`).
- **choices:** el estado de un pedido solo puede ser BORRADOR, CONFIRMADO, FACTURADO o COBRADO. Se define con `choices` en el campo `nombre` del modelo Estado. Esto lo comprueba Django en los formularios (por ejemplo en el panel), no la base de datos.
- **Precio e IVA en la línea:** la línea guarda el precio unitario y el IVA que tenían en el momento de la venta. Si luego cambia el precio del producto, los pedidos antiguos no se modifican.

### Normalización

El modelo está en tercera forma normal: no hay campos repetidos ni listas dentro de un campo (1FN), cada tabla tiene una clave `id` y los demás campos dependen de ella entera (2FN), y no hay datos que dependan de otro campo que no sea la clave (3FN). Por ejemplo, el nombre del cliente se guarda solo en Cliente y el pedido solo apunta a él con `cliente_id`.

## 2. Diagrama entidad-relación

![Diagrama entidad-relación del MiniERP](diagrama_er.png)

Campos principales de cada tabla. `PK` es clave primaria, `FK` clave foránea y `UQ` valor único. Cada línea une una tabla "uno" con una tabla "muchos" e indica su política de borrado.

Versión en texto del mismo diagrama:

```
┌───────────────────────┐                    ┌───────────────────────┐
│ CLIENTE        (core) │                    │ ESTADO         (core) │
├───────────────────────┤                    ├───────────────────────┤
│ PK id                 │                    │ PK id                 │
│    nombre             │                    │ UQ nombre             │
│ UQ nif                │                    └───────────┬───────────┘
│ UQ email              │                                │ 1
│    direccion          │                                │
└───────────┬───────────┘                                │ N
            │ 1                                          │
            │                         ┌──────────────────┴────────┐
            │ N                       │ PEDIDO          (ventas)  │
            └────────────────────────>├───────────────────────────┤
                                      │ PK id                     │
                                      │ FK cliente_id → CLIENTE   │
                                      │ FK estado_id  → ESTADO    │
                                      │    fecha                  │
                                      │    total                  │
                                      └──────────────┬────────────┘
                                                     │ 1
                                                     │
                                                     │ N
┌───────────────────────┐             ┌──────────────┴────────────┐
│ PRODUCTO       (core) │ 1        N  │ LINEAPEDIDO     (ventas)  │
├───────────────────────┤────────────>├───────────────────────────┤
│ PK id                 │             │ PK id                     │
│ UQ sku                │             │ FK pedido_id   → PEDIDO   │
│    nombre             │             │ FK producto_id → PRODUCTO │
│    precio_base        │             │    cantidad   (CHECK > 0) │
│    iva                │             │    precio_unitario        │
└───────────────────────┘             │    iva                    │
                                      └───────────────────────────┘
```

Resumen de las relaciones con su política de borrado:

```
CLIENTE  1──N PEDIDO       (RESTRICT)
ESTADO   1──N PEDIDO       (RESTRICT)
PEDIDO   1──N LINEAPEDIDO  (CASCADE)
PRODUCTO 1──N LINEAPEDIDO  (RESTRICT)
```

## 3. Estructura del proyecto

```
mi_minierp/
├── manage.py
├── minierp/        (settings.py, urls.py…)
├── core/           (admin.py, models.py)
├── ventas/         (admin.py, models.py)
├── README.md
└── diagrama_er.png (imagen del diagrama del README)
```

## 4. Cómo ejecutarlo

```
uv sync
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

Después se entra en http://127.0.0.1:8000/admin/ con el superusuario.
