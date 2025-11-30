from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Prefetch
from rest_framework.decorators import api_view
from rest_framework.response import Response

# Importa todos los modelos y serializers que usaremos
from .models import (
    Pedido,
    Producto, 
    Categoria, 
    OpcionCompra, 
    ConfiguracionCalendario
)
from .serializers import (
    ProductoListSerializer, 
    ProductoDetailSerializer, 
    CategoriaSerializer, 
    ConfiguracionCalendarioSerializer,
    PedidoCreateSerializer
)

# ---
# Vistas del Catálogo de Productos
# ---

class ProductoListView(generics.ListAPIView):
    """
    Vista para LISTAR todos los productos disponibles.
    Usa el serializer 'List' (simplificado).
    URL: /api/productos/
    """
    serializer_class = ProductoListSerializer

    def get_queryset(self):
        """
        Sobrescribimos esto para optimizar y filtrar.
        """
        # 1. Pre-cargamos las opciones de compra que SÍ están disponibles
        opciones_disponibles = Prefetch(
            'opciones', 
            queryset=OpcionCompra.objects.filter(disponible=True)
        )
        
        # 2. Traemos solo productos disponibles y aplicamos el pre-filtro
        queryset = Producto.objects.filter(disponible=True).prefetch_related(
            'categoria', 
            opciones_disponibles
        )
        return queryset


class ProductoDetailView(generics.RetrieveAPIView):
    """
    Vista para ver el DETALLE de UN solo producto.
    Usa el serializer 'Detail' (con variedades y toda la info).
    URL: /api/productos/<slug-del-producto>/
    """
    serializer_class = ProductoDetailSerializer
    lookup_field = 'slug' # Usamos el 'slug' (ej. 'canapes-50') en la URL en vez del ID

    def get_queryset(self):
        """
        Hacemos el mismo filtro/optimización que en la lista.
        """
        opciones_disponibles = Prefetch(
            'opciones', 
            queryset=OpcionCompra.objects.filter(disponible=True)
        )
        # Aquí también pre-cargamos las variedades
        queryset = Producto.objects.filter(disponible=True).prefetch_related(
            'categoria', 
            opciones_disponibles, 
            'variedades'
        )
        return queryset

# ---
# Vistas de Categorías
# ---

class CategoriaListView(generics.ListAPIView):
    """
    Vista para LISTAR todas las categorías.
    URL: /api/categorias/
    """
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer

# ---
# Vistas de Configuración
# ---

class ConfiguracionCalendarioView(APIView):
    """
    Vista para traer la configuración general del calendario.
    (Límite de 800, buffer de 200, etc.)
    URL: /api/configuracion-calendario/
    """
    def get(self, request, format=None):
        # Usamos el método .load() que creamos en el modelo
        config = ConfiguracionCalendario.load() 
        serializer = ConfiguracionCalendarioSerializer(config)
        return Response(serializer.data)

# ---
# Vistas de Pedidos (Checkout)
# ---

class PedidoCreateView(generics.ListCreateAPIView):
    """
    Vista EXCLUSIVA para crear nuevos pedidos (Checkout).
    Recibe el JSON del carrito, valida reglas y crea el pedido.
    URL: /api/pedidos/crear/
    """
    queryset = Pedido.objects.none()
    serializer_class = PedidoCreateSerializer

@api_view(['GET'])
def saludo_api(request):
    return Response({"mensaje": "¡Hola desde Django!", "estado": "exitoso"})