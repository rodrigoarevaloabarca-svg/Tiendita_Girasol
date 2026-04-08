from django.views.generic import ListView, DetailView, TemplateView
from .models import Category, Product


class LandingPageView(TemplateView):
    template_name = "landing.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["featured_products"] = Product.active.filter(is_featured=True)[:8]
        context["categories"] = Category.objects.filter(is_active=True, parent=None)[:6]
        return context


class CatalogListView(ListView):
    model = Product
    template_name = "catalog/list.html"
    context_object_name = "products"
    paginate_by = 12

    def get_queryset(self):
        queryset = Product.active.select_related("category").prefetch_related("images")

        category_ids = self.request.GET.getlist("category")
        if category_ids:
            queryset = queryset.filter(category_id__in=category_ids)

        category_slug = self.request.GET.get("category")
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        price_min = self.request.GET.get("price_min")
        if price_min:
            queryset = queryset.filter(base_price__gte=price_min)

        price_max = self.request.GET.get("max_price")
        if price_max:
            queryset = queryset.filter(base_price__lte=price_max)

        in_stock = self.request.GET.get("in_stock")
        if in_stock:
            queryset = queryset.filter(stock__gt=0)

        is_featured = self.request.GET.get("is_featured")
        if is_featured:
            queryset = queryset.filter(is_featured=True)

        search = self.request.GET.get("search")
        if search:
            queryset = (
                queryset.filter(name__icontains=search)
                | queryset.filter(description__icontains=search)
                | queryset.filter(tags__icontains=search)
            )

        ordering = self.request.GET.get("ordering", "-created_at")
        if ordering == "price_asc":
            queryset = queryset.order_by("base_price")
        elif ordering == "price_desc":
            queryset = queryset.order_by("-base_price")
        else:
            queryset = queryset.order_by(ordering)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.filter(
            is_active=True, parent=None
        ).prefetch_related("subcategories")
        context["all_categories"] = Category.objects.filter(
            is_active=True, parent=None
        ).prefetch_related("subcategories")
        context["filters"] = self.request.GET
        return context


class ProductDetailView(DetailView):
    model = Product
    template_name = "catalog/detail.html"
    context_object_name = "product"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Product.active.select_related("category").prefetch_related(
            "images", "variants"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["related_products"] = Product.active.filter(
            category=self.object.category
        ).exclude(pk=self.object.pk)[:4]
        return context
