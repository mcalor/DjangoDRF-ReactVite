from django.urls import path
from . import views
from .views import saludo_api
urlpatterns = [
    path('configuracion-calendario/',views.ConfiguracionCalendarioView.as_view(),name='config-calendario'),
    path('categorias/',views.CategoriaListView.as_view(),name='categoria-list'),
    path('productos/',views.ProductoListView.as_view(), name='producto-list'),
    path('productos/<slug:slug>/',views.ProductoDetailView.as_view(),name='producto-detail'),
    path('pedidos/crear/',views.PedidoCreateView.as_view(),name='pedido-create'),
    path('saludo/', saludo_api, name='saludo-api'),
]