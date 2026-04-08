from django.core.management.base import BaseCommand
from django.utils.text import slugify
from apps.catalog.models import Category


class Command(BaseCommand):
    help = "Crea las categorias iniciales para Tiendita Girasol"

    CATEGORIES = [
        {
            "name": "Impresion Digital",
            "description": "Servicios de impresion digital de alta calidad en diversos materiales y formatos",
            "order": 1,
            "subcategories": [
                {"name": "Tarjetas de Presentacion", "order": 1},
                {"name": "Flyers y Volantes", "order": 2},
                {"name": "Brochures y Catalogos", "order": 3},
                {"name": "Posters y Afiches", "order": 4},
                {"name": "Hojas Membretadas", "order": 5},
                {"name": "Sobres Personalizados", "order": 6},
            ],
        },
        {
            "name": "Gran Formato",
            "description": "Impresion de gran formato para banners, lonas y senalizacion",
            "order": 2,
            "subcategories": [
                {"name": "Banners y Lonas", "order": 1},
                {"name": "Vinilos Adhesivos", "order": 2},
                {"name": "Senalizacion", "order": 3},
                {"name": "Roll Ups y Displays", "order": 4},
            ],
        },
        {
            "name": "Packaging",
            "description": "Diseno y produccion de empaques y envases personalizados",
            "order": 3,
            "subcategories": [
                {"name": "Cajas Personalizadas", "order": 1},
                {"name": "Bolsas con Logo", "order": 2},
                {"name": "Etiquetas y Stickers", "order": 3},
                {"name": "Envoltorios", "order": 4},
            ],
        },
        {
            "name": "Merchandising",
            "description": "Articulos promocionales y merchandising corporativo",
            "order": 4,
            "subcategories": [
                {"name": "Camisetas Estampadas", "order": 1},
                {"name": "Tazas Personalizadas", "order": 2},
                {"name": "Gorras Bordadas", "order": 3},
                {"name": "Llaveros y Pins", "order": 4},
                {"name": "Bolsos Tote", "order": 5},
            ],
        },
        {
            "name": "Papeleria Corporativa",
            "description": "Papeleria completa para la imagen corporativa de tu empresa",
            "order": 5,
            "subcategories": [
                {"name": "Carpetas", "order": 1},
                {"name": "Bloc de Notas", "order": 2},
                {"name": "Agendas y Calendarios", "order": 3},
                {"name": "Credenciales y Gafetes", "order": 4},
            ],
        },
        {
            "name": "Diseno Grafico",
            "description": "Servicios profesionales de diseno grafico y branding",
            "order": 6,
            "subcategories": [
                {"name": "Logotipos", "order": 1},
                {"name": "Manual de Marca", "order": 2},
                {"name": "Diseno para Redes Sociales", "order": 3},
                {"name": "Ilustracion Personalizada", "order": 4},
            ],
        },
        {
            "name": "Impresion Textil",
            "description": "Estampado y serigrafia sobre todo tipo de textiles",
            "order": 7,
            "subcategories": [
                {"name": "Serigrafia", "order": 1},
                {"name": "Sublimacion", "order": 2},
                {"name": "DTF (Direct to Film)", "order": 3},
                {"name": "Bordado", "order": 4},
            ],
        },
        {
            "name": "Material POP",
            "description": "Material de punto de venta para exhibicion y promocion de productos",
            "order": 8,
            "subcategories": [
                {"name": "Displays de Mostrador", "order": 1},
                {"name": "Stands Publicitarios", "order": 2},
                {"name": "Cenefas y Banderolas", "order": 3},
            ],
        },
    ]

    def handle(self, *args, **kwargs):
        created_count = 0
        for cat_data in self.CATEGORIES:
            category, created = Category.objects.get_or_create(
                slug=slugify(cat_data["name"]),
                defaults={
                    "name": cat_data["name"],
                    "description": cat_data["description"],
                    "order": cat_data["order"],
                    "is_active": True,
                },
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f"  Categoria creada: {category.name}")
                )
                created_count += 1
            else:
                self.stdout.write(self.style.WARNING(f"  Ya existe: {category.name}"))

            for sub_data in cat_data.get("subcategories", []):
                sub, sub_created = Category.objects.get_or_create(
                    slug=slugify(sub_data["name"]),
                    defaults={
                        "name": sub_data["name"],
                        "parent": category,
                        "order": sub_data["order"],
                        "is_active": True,
                    },
                )
                if sub_created:
                    self.stdout.write(
                        self.style.SUCCESS(f"    Subcategoria creada: {sub.name}")
                    )
                    created_count += 1

        self.stdout.write("")
        self.stdout.write(
            self.style.SUCCESS(
                f"Proceso completado. {created_count} categorias creadas."
            )
        )
