from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Avg, Count, Q, Sum
from django.http import JsonResponse
from django.urls import reverse
from django.utils import timezone
from django.views import View
from django.views.generic import DetailView, ListView, TemplateView

from apps.catalog.models import Category, Product, ProductImage
from apps.orders.models import Order, Payment
from apps.users.models import CustomUser, UserProfile


class AdminRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != "ADMIN":
            from django.http import HttpResponseForbidden

            return HttpResponseForbidden(
                "Acceso denegado. Se requiere rol de administrador."
            )
        return super().dispatch(request, *args, **kwargs)


class AdminDashboardView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    template_name = "admin/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        total_sales = (
            Order.objects.filter(
                status__in=["CONFIRMED", "PROCESSING", "SHIPPED", "DELIVERED"]
            ).aggregate(total=Sum("total_amount"))["total"]
            or 0
        )

        total_orders = Order.objects.count()

        total_customers = CustomUser.objects.filter(role="CLIENT").count()

        low_stock_count = Product.objects.filter(stock__lte=5, is_active=True).count()

        recent_orders = Order.objects.select_related("user", "payment").order_by(
            "-created_at"
        )[:5]

        top_products = (
            Order.objects.values("items__product_name")
            .annotate(
                total_sold=Sum("items__quantity"),
                total_revenue=Sum("items__subtotal"),
            )
            .order_by("-total_sold")[:5]
        )

        low_stock_products = (
            Product.objects.filter(stock__lte=5, is_active=True)
            .select_related("category")
            .order_by("stock")[:5]
        )

        context.update(
            {
                "total_sales": total_sales,
                "total_orders": total_orders,
                "total_customers": total_customers,
                "low_stock_count": low_stock_count,
                "recent_orders": recent_orders,
                "top_products": top_products,
                "low_stock_products": low_stock_products,
                "products": Product.objects.select_related("category")
                .prefetch_related("images")
                .order_by("-created_at")[:20],
            }
        )

        return context


class AdminOrdersView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    model = Order
    template_name = "admin/orders.html"
    context_object_name = "orders"
    paginate_by = 20

    def get_queryset(self):
        qs = Order.objects.select_related("user", "payment").prefetch_related("items")

        status_filter = self.request.GET.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)

        date_from = self.request.GET.get("date_from")
        if date_from:
            qs = qs.filter(created_at__gte=date_from)

        date_to = self.request.GET.get("date_to")
        if date_to:
            qs = qs.filter(created_at__lte=date_to)

        search = self.request.GET.get("search")
        if search:
            qs = qs.filter(
                Q(order_number__icontains=search)
                | Q(shipping_name__icontains=search)
                | Q(shipping_email__icontains=search)
            )

        return qs.order_by("-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filters"] = self.request.GET
        context["status_choices"] = Order.STATUS_CHOICES
        return context


class AdminOrderDetailView(LoginRequiredMixin, AdminRequiredMixin, DetailView):
    model = Order
    template_name = "admin/order_detail.html"
    context_object_name = "order"
    slug_field = "order_number"
    slug_url_kwarg = "order_number"

    def get_queryset(self):
        return (
            Order.objects.select_related("user", "payment")
            .prefetch_related("items")
            .all()
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["payment"] = getattr(self.object, "payment", None)
        context["label_url"] = reverse(
            "public_shipping_label", kwargs={"order_number": self.object.order_number}
        )
        return context


class AdminCustomersView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    model = CustomUser
    template_name = "admin/customers.html"
    context_object_name = "customers"
    paginate_by = 20

    def get_queryset(self):
        return (
            CustomUser.objects.filter(role="CLIENT")
            .select_related("profile")
            .annotate(
                order_count=Count("orders"),
                total_spent=Sum(
                    "orders__total_amount",
                    filter=Q(
                        orders__status__in=[
                            "CONFIRMED",
                            "PROCESSING",
                            "SHIPPED",
                            "DELIVERED",
                        ]
                    ),
                ),
            )
            .order_by("-date_joined")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filters"] = self.request.GET
        return context


class AdminCustomerUpdateView(LoginRequiredMixin, AdminRequiredMixin, View):
    def post(self, request, pk):
        try:
            customer = CustomUser.objects.select_related("profile").get(pk=pk)
            customer.first_name = request.POST.get("first_name", customer.first_name)
            customer.last_name = request.POST.get("last_name", customer.last_name)
            customer.email = request.POST.get("email", customer.email)
            customer.phone = request.POST.get("phone", customer.phone)

            is_active = request.POST.get("is_active")
            customer.is_active = is_active != "off"

            customer.save()

            profile, _ = UserProfile.objects.get_or_create(user=customer)
            profile.tipo_cliente = request.POST.get(
                "tipo_cliente", profile.tipo_cliente
            )
            profile.empresa = request.POST.get("empresa", profile.empresa or "")
            profile.rut = request.POST.get("rut", profile.rut or "")
            profile.direccion = request.POST.get("direccion", profile.direccion or "")
            profile.ciudad = request.POST.get("ciudad", profile.ciudad or "")
            profile.region = request.POST.get("region", profile.region or "")
            profile.save()

            return JsonResponse({"success": True, "message": "Cliente actualizado"})
        except CustomUser.DoesNotExist:
            return JsonResponse(
                {"success": False, "error": "Cliente no encontrado"}, status=404
            )
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)


class AdminCustomerToggleView(LoginRequiredMixin, AdminRequiredMixin, View):
    def post(self, request, pk):
        try:
            customer = CustomUser.objects.get(pk=pk)
            customer.is_active = not customer.is_active
            customer.save()
            status = "activado" if customer.is_active else "desactivado"
            return JsonResponse(
                {
                    "success": True,
                    "is_active": customer.is_active,
                    "message": f"Cliente {status}",
                }
            )
        except CustomUser.DoesNotExist:
            return JsonResponse(
                {"success": False, "error": "Cliente no encontrado"}, status=404
            )
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)


class AdminCustomerDeleteView(LoginRequiredMixin, AdminRequiredMixin, View):
    def post(self, request, pk):
        try:
            customer = CustomUser.objects.get(pk=pk)
            customer.delete()
            return JsonResponse({"success": True, "message": "Cliente eliminado"})
        except CustomUser.DoesNotExist:
            return JsonResponse(
                {"success": False, "error": "Cliente no encontrado"}, status=404
            )
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)


class AdminStockView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    model = Product
    template_name = "admin/stock.html"
    context_object_name = "products"
    paginate_by = 20

    def get_queryset(self):
        qs = Product.objects.select_related("category").all()

        low_stock = self.request.GET.get("low_stock")
        if low_stock and low_stock.lower() == "true":
            qs = qs.filter(stock__lte=5)

        category = self.request.GET.get("category")
        if category:
            qs = qs.filter(category_id=category)

        search = self.request.GET.get("search")
        if search:
            qs = qs.filter(name__icontains=search)

        return qs.order_by("stock")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Product.objects.values_list(
            "category__id", "category__name"
        ).distinct()
        context["filters"] = self.request.GET
        return context


class AdminReceiptsView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    model = Payment
    template_name = "admin/receipts.html"
    context_object_name = "payments"
    paginate_by = 20

    def get_queryset(self):
        return (
            Payment.objects.select_related("order__user")
            .filter(status__in=["PENDING", "REVIEWING"])
            .order_by("created_at")
        )


class AdminProductsView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    model = Product
    template_name = "admin/products.html"
    context_object_name = "products"
    paginate_by = 20

    def get_queryset(self):
        qs = Product.objects.select_related("category").prefetch_related("images")

        status_filter = self.request.GET.get("status")
        if status_filter == "active":
            qs = qs.filter(is_active=True)
        elif status_filter == "inactive":
            qs = qs.filter(is_active=False)

        category = self.request.GET.get("category")
        if category:
            qs = qs.filter(category_id=category)

        search = self.request.GET.get("search")
        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(description__icontains=search))

        return qs.order_by("-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        categories = Category.objects.filter(is_active=True).order_by("name")
        context["categories"] = categories
        context["categories_json"] = [
            {"id": cat.id, "name": cat.name} for cat in categories
        ]
        context["filters"] = self.request.GET
        return context


class AdminProductCreateView(LoginRequiredMixin, AdminRequiredMixin, View):
    def post(self, request):
        try:
            category = Category.objects.get(id=request.POST.get("category"))
            product = Product.objects.create(
                name=request.POST.get("name"),
                category=category,
                short_desc=request.POST.get("short_desc", ""),
                description=request.POST.get("description", ""),
                base_price=request.POST.get("base_price", 0),
                stock=request.POST.get("stock", 0),
                min_order=request.POST.get("min_order", 1),
                unit=request.POST.get("unit", "unidad"),
                is_featured=request.POST.get("is_featured") == "on",
                is_active=request.POST.get("is_active") != "off",
            )

            images = request.FILES.getlist("images")
            for i, image in enumerate(images):
                ProductImage.objects.create(
                    product=product,
                    image=image,
                    is_primary=(i == 0 and not request.POST.get("image_urls")),
                )

            image_urls = request.POST.get("image_urls", "")
            if image_urls:
                urls = [u.strip() for u in image_urls.split(",") if u.strip()]
                start_idx = len(images)
                for i, url in enumerate(urls):
                    ProductImage.objects.create(
                        product=product,
                        image_url=url,
                        is_primary=(i == 0 and start_idx == 0),
                    )

            return JsonResponse(
                {
                    "success": True,
                    "product": {
                        "id": product.id,
                        "name": product.name,
                        "category": product.category.name,
                        "base_price": float(product.base_price),
                        "stock": product.stock,
                        "unit": product.unit,
                        "is_active": product.is_active,
                    },
                }
            )
        except Category.DoesNotExist:
            return JsonResponse(
                {"success": False, "error": "Categoría no encontrada"}, status=400
            )
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)


class AdminProductUpdateView(LoginRequiredMixin, AdminRequiredMixin, View):
    def post(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
            product.name = request.POST.get("name", product.name)
            product.short_desc = request.POST.get("short_desc", product.short_desc)
            product.description = request.POST.get("description", product.description)
            product.base_price = request.POST.get("base_price", product.base_price)
            product.stock = request.POST.get("stock", product.stock)
            product.min_order = request.POST.get("min_order", product.min_order)
            product.unit = request.POST.get("unit", product.unit)
            product.is_featured = request.POST.get("is_featured") == "on"
            product.is_active = request.POST.get("is_active") != "off"

            category_id = request.POST.get("category")
            if category_id:
                product.category = Category.objects.get(id=category_id)

            product.save()

            images = request.FILES.getlist("images")
            for image in images:
                ProductImage.objects.create(
                    product=product, image=image, is_primary=False
                )

            image_urls = request.POST.get("image_urls", "")
            if image_urls:
                urls = [u.strip() for u in image_urls.split(",") if u.strip()]
                for url in urls:
                    ProductImage.objects.create(
                        product=product, image_url=url, is_primary=False
                    )

            return JsonResponse(
                {
                    "success": True,
                    "product": {
                        "id": product.id,
                        "name": product.name,
                        "category": product.category.name,
                        "base_price": float(product.base_price),
                        "stock": product.stock,
                        "unit": product.unit,
                        "is_active": product.is_active,
                    },
                }
            )
        except Product.DoesNotExist:
            return JsonResponse(
                {"success": False, "error": "Producto no encontrado"}, status=404
            )
        except Category.DoesNotExist:
            return JsonResponse(
                {"success": False, "error": "Categoría no encontrada"}, status=400
            )
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)


class AdminProductDeleteView(LoginRequiredMixin, AdminRequiredMixin, View):
    def post(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
            product_name = product.name
            product.delete()
            return JsonResponse(
                {"success": True, "message": f'Producto "{product_name}" eliminado'}
            )
        except Product.DoesNotExist:
            return JsonResponse(
                {"success": False, "error": "Producto no encontrado"}, status=404
            )
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)


class AdminProductToggleView(LoginRequiredMixin, AdminRequiredMixin, View):
    def post(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
            product.is_active = not product.is_active
            product.save()
            status = "activado" if product.is_active else "suspendido"
            return JsonResponse(
                {
                    "success": True,
                    "is_active": product.is_active,
                    "message": f"Producto {status}",
                }
            )
        except Product.DoesNotExist:
            return JsonResponse(
                {"success": False, "error": "Producto no encontrado"}, status=404
            )
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)
