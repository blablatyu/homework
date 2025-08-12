"""mysite URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.conf.urls.i18n import i18n_patterns
from django.views.generic import TemplateView
from django.contrib.sitemaps.views import sitemap
from shopapp.sitemaps import ShopSitemap
from shopapp.views import LatestProductsFeed


from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

sitemaps = {
    'shop': ShopSitemap,
}

urlpatterns = [
    #OpenAPI JSON
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),

    #Swagger UI
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),

    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),

    #sitemap
    path("sitemap.xml", sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),

    #RSS feed
    path("products/latest/feed/", LatestProductsFeed(), name='product-feed'),

    path('', TemplateView.as_view(template_name='index.html'), name='index'),
]

urlpatterns += i18n_patterns(
    path("admin/", admin.site.urls),
    path("shop/", include("shopapp.urls")),
    path("accounts/", include("myauth.urls")),
    path("api/", include("shopapp.api_urls")),  #API роутер
    path("blog/", include("blogapp.urls")),
    path("", TemplateView.as_view(template_name="index.html")),
)

if settings.DEBUG:
    import debug_toolbar
    urlpatterns += [
        path("__debug__/", include(debug_toolbar.urls)),
    ]