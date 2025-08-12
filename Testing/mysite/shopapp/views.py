from timeit import default_timer
from django.contrib.auth.decorators import user_passes_test
from django.contrib.syndication.views import Feed
from django.http import JsonResponse, HttpResponse, HttpRequest, HttpResponseRedirect, Http404
from django.shortcuts import render, reverse
from django.urls import reverse_lazy, reverse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from .models import Product, Order
from django.views.generic import ListView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.core.cache import cache
from .serializers import OrderSerializer

class ShopIndexView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        products = [
            ('Laptop', 1999),
            ('Desktop', 2999),
            ('Smartphone', 999),
        ]
        context = {
            "time_running": default_timer(),
            "products": products,
        }
        return render(request, 'shopapp/shop-index.html', context=context)


class ProductsListView(ListView):
    template_name = "shopapp/products-list.html"
    context_object_name = "products"
    queryset = Product.objects.filter(archived=False)


class ProductDetailsView(DetailView):
    template_name = "shopapp/product-details.html"
    model = Product
    context_object_name = "product"


class ProductCreateView(CreateView):
    model = Product
    fields = "name", "price", "description", "discount"
    success_url = reverse_lazy("shopapp:products-list")


class ProductUpdateView(UpdateView):
    model = Product
    fields = "name", "price", "description", "discount"
    template_name_suffix = "_update_form"

    def get_success_url(self):
        return reverse("shopapp:products-details", kwargs={"pk": self.object.pk})


class ProductDeleteView(DeleteView):
    model = Product
    success_url = reverse_lazy("shopapp:products_list")

    def form_valid(self, form):
        self.object.archived = True
        self.object.save()
        return HttpResponseRedirect(self.get_success_url())


class OrdersListView(LoginRequiredMixin, ListView):
    queryset = (
        Order.objects
        .select_related("user")
        .prefetch_related("products")
    )


class OrderDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "shopapp.view_order"
    queryset = (
        Order.objects
        .select_related("user")
        .prefetch_related("products")
    )


@method_decorator(user_passes_test(lambda u: u.is_staff), name="dispatch")
class OrdersExportView(View):
    def get(self, request, *args, **kwargs):
        orders = Order.objects.select_related("user").prefetch_related("products").all()

        data = {
            "orders": [
                {
                    "id": order.id,
                    "address": order.delivery_address,
                    "promocode": order.promocode,
                    "user_id": order.user.id,
                    "products": [product.id for product in order.products.all()],
                }
                for order in orders
            ]
        }
        return JsonResponse(data)

class LatestProductsFeed(Feed):
    title = "Latest Products"
    link = "/products/latest/feed/"
    description = "Updates on latest products."

    def items(self):
        return Product.objects.order_by('-created_at')[:5]

    def item_title(self, item):
        return item.name

    def item_description(self, item):
        return item.description

    def item_link(self, item):
        return item.get_absolute_url()

class UserOrdersListView(LoginRequiredMixin, ListView):
    template_name = "shopapp/user-orders.html"
    context_object_name = "orders"

    def dispatch(self, request, *args, **kwargs):
        self.owner = get_object_or_404(User, pk=kwargs["user_id"])
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Order.objects.filter(user=self.owner).order_by("pk").prefetch_related("products")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["owner"] = self.owner
        return context


class UserOrdersExportView(View):
    def get(self, request, user_id: int, *args, **kwargs):
        user = get_object_or_404(User, pk=user_id)
        cache_key = f"user_orders_export_{user_id}"
        data = cache.get(cache_key)
        if data is None:
            orders = Order.objects.filter(user=user).order_by("pk").prefetch_related("products")
            data = OrderSerializer(orders, many=True).data
            cache.set(cache_key, data, 300)  # 5 минут
        return JsonResponse({"orders": data})