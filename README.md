# Tiendita Girasol - E-commerce de Impresión Digital

Sistema de tienda en línea para servicios de impresión digital, desarrollado con Django, Alpine.js y Tailwind CSS.

## Características

- **Autenticación**: JWT con cookies httpOnly, blacklist en logout
- **Catálogo de productos**: Categorías jerárquicas, productos con variantes e imágenes
- **Carrito de compras**: Persistente, soporte para invitados con fusión al login
- **Checkout**: Flujo multipaso (Contacto, Resumen, Pago, Confirmación)
- **Gestión de pedidos**: Estados, descuento de stock atómico, etiquetas de envío
- **Perfil de usuario**: Datos personales, dirección, RUT chileno
- **Panel de administración**:
  - Dashboard con estadísticas y gráfico de ventas
  - Gestión de productos (CRUD, activar/desactivar, imágenes)
  - Gestión de clientes (CRUD, activar/desactivar)
  - Gestión de pedidos (estados, etiquetas de envío)
  - Verificación de comprobantes de pago

## Requisitos

- Python 3.10+
- Django 5.1+

## Instalación

1. **Clonar el proyecto**
```bash
git clone <repo-url>
cd Girasol
```

2. **Crear entorno virtual**
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Configurar variables de entorno**
```bash
copy .env.example .env
# Editar .env con tus configuraciones
```

5. **Ejecutar migraciones**
```bash
python manage.py migrate --settings=config.settings.development
```

6. **Crear datos de prueba**
```bash
python manage.py seed_categories --settings=config.settings.development
python desarrollo/create_test_data.py
```

7. **Iniciar servidor**
```bash
python manage.py runserver --settings=config.settings.development
```

8. **Acceder al sitio**
```
http://127.0.0.1:8000
```

## Estructura del Proyecto

```
Girasol/
├── apps/
│   ├── users/
│   │   ├── templates/users/      # login.html, register.html, profile.html
│   │   ├── views.py              # API DRF (JWT, registro, perfil)
│   │   ├── views_templates.py    # Vistas HTML
│   │   └── middleware.py         # JWTSessionMiddleware
│   ├── catalog/
│   │   ├── templates/catalog/    # list.html, detail.html
│   │   ├── templates/            # landing.html
│   │   └── views.py
│   ├── cart/
│   │   ├── templates/cart/       # cart.html
│   │   └── services.py           # get_or_create_cart, merge_guest_cart
│   ├── orders/
│   │   ├── templates/orders/     # checkout.html, my_orders.html, etc.
│   │   └── services.py           # create_order_from_cart
│   └── dashboard/
│       └── templates/admin/      # dashboard.html, orders.html, etc.
├── config/
│   └── settings/
│       ├── base.py
│       ├── development.py
│       ├── testing.py
│       └── production.py
├── static/
│   ├── css/
│   │   ├── girasol.css           # Estilos globales del sistema de diseño
│   │   ├── landing.css           # Estilos de la página de inicio
│   │   ├── catalog.css           # Estilos del catálogo
│   │   └── cart.css              # Estilos del carrito
│   └── js/
│       ├── alpine_store.js       # Stores globales Alpine (cart, global)
│       ├── catalog-filters.js
│       ├── catalog-detail.js
│       ├── login.js
│       ├── register.js
│       ├── profile.js
│       ├── checkout.js
│       ├── cart-page.js
│       ├── admin-dashboard.js
│       ├── admin-orders.js
│       ├── admin-receipts.js
│       └── admin-order-detail.js
├── templates/
│   ├── base.html                 # Layout base
│   └── partials/                 # navbar, footer, messages
├── media/                        # Archivos subidos
└── desarrollo/
    └── create_test_data.py
```

## Credenciales de Prueba

| Rol | Email | Contraseña |
|-----|-------|------------|
| Admin | admin@girasol.cl | admin123 |
| Cliente | cliente1@test.cl | cliente123 |
| Cliente | cliente2@test.cl | cliente123 |

## Roles de Usuario

- **ADMIN**: Acceso total al panel de administración
- **CLIENTE**: Acceso a tienda, perfil y pedidos

## Panel de Administración

Acceso: `http://127.0.0.1:8000/admin-panel/`

### Productos
- Crear, editar, eliminar productos
- Activar/desactivar productos
- Gestión de imágenes (URL o upload)
- Categorías jerárquicas

### Clientes
- Ver lista de clientes
- Editar datos (excepto RUT — dato protegido)
- Activar/desactivar clientes

### Pedidos
- Lista con filtros por estado y fecha
- Detalle de pedido con actualización de estado
- Generación de etiqueta de envío (imprimible)
- Verificación de comprobantes de pago

## API Endpoints

### Autenticación
- `POST /api/auth/register/` - Registro
- `POST /api/auth/login/` - Login
- `POST /api/auth/logout/` - Logout
- `POST /api/auth/refresh/` - Refresh token
- `GET /api/auth/me/` - Datos usuario
- `PATCH /api/auth/me/` - Actualizar usuario

### Catálogo
- `GET /api/catalog/` - Lista productos
- `GET /api/catalog/{slug}/` - Detalle producto
- `GET /api/categories/` - Categorías

### Carrito
- `GET /api/cart/` - Ver carrito
- `POST /api/cart/add/` - Agregar item
- `PATCH /api/cart/items/{id}/` - Actualizar cantidad
- `DELETE /api/cart/items/{id}/delete/` - Eliminar item

### Pedidos
- `POST /api/orders/create/` - Crear pedido
- `GET /api/orders/` - Lista pedidos usuario
- `GET /api/orders/{id}/` - Detalle pedido

Documentación interactiva: `http://127.0.0.1:8000/api/docs/`

## Validaciones Especiales

### RUT Chileno
- Formato: `12.345.678-9`
- Validación del dígito verificador con `validate_rut_chileno()` en `apps/users/serializers.py`
- Obligatorio en registro y checkout
- Dato protegido en panel admin (solo lectura)

### Precios
- Sin decimales (formato chileno, CLP)
- `base_price` es el precio final — IVA ya incluido, no se recalcula
- Envío gratis sobre $50.000

### Regiones de Chile
- 16 regiones disponibles en dropdown
- Obligatorio para direcciones de envío

## Comandos Útiles

```bash
# Desarrollo
python manage.py runserver --settings=config.settings.development

# Migraciones
python manage.py makemigrations --settings=config.settings.development
python manage.py migrate --settings=config.settings.development

# Tests
pytest
pytest apps/cart/
pytest -k "test_nombre"

# Datos de prueba
python manage.py seed_categories --settings=config.settings.development
python desarrollo/create_test_data.py

# Superusuario
python manage.py createsuperuser --settings=config.settings.development
```

## Tecnologías

| Capa | Tecnología |
|------|-----------|
| Backend | Django 5.1, Django REST Framework 3.15 |
| Auth | SimpleJWT (cookies httpOnly) |
| Frontend | Alpine.js v3, Tailwind CSS (CDN) |
| Base de datos | SQLite (desarrollo), PostgreSQL (producción) |
| Imágenes | Pillow, WhiteNoise (archivos estáticos) |
| API Docs | drf-spectacular (Swagger UI) |

## Licencia

MIT License
