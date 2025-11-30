from django.db import transaction
from rest_framework.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum
from rest_framework import serializers
from .models import (
    Categoria, Variedad, 
    Producto, OpcionCompra, 
    ConfiguracionCalendario,Pedido, 
    ItemPedido, ConfiguracionBandeja, 
    FechaBloqueada
    # Nota: Los modelos de Pedido los crearemos en un serializer aparte
    # para el checkout, ya que es más complejo.
)

# ----------------------------------------------
# Serializers del Calendario y Opciones
# ----------------------------------------------

class ConfiguracionCalendarioSerializer(serializers.ModelSerializer):
    """
    Expone tus reglas de negocio (800 unidades, 200 de buffer)
    para que el frontend pueda consultarlas.
    """
    class Meta:
        model = ConfiguracionCalendario
        fields = (
            'limite_unidades_diarias', 
            'buffer_exceso_unidades', 
            'dias_anticipacion_minimo'
        )

class VariedadSerializer(serializers.ModelSerializer):
    """
    Expone un solo "sabor" (ej. "Ave Pimentón").
    """
    class Meta:
        model = Variedad
        fields = ('id', 'nombre', 'descripcion')


class OpcionCompraSerializer(serializers.ModelSerializer):
    """
    Expone una opción de precio (ej. "50 Unidades" - $15.000).
    Será "anidado" dentro del Producto.
    """
    class Meta:
        model = OpcionCompra
        fields = (
            'id', 
            'nombre', 
            'precio', 
            'multiplicador_paquete', 
            'valor_unidades' # Las "unidades" que gasta del calendario
        )

# ----------------------------------------------
# Serializers del Catálogo de Productos
# ----------------------------------------------

class CategoriaSerializer(serializers.ModelSerializer):
    """
    Expone tus categorías (Coctelería Salada, Repostería, etc.).
    """
    class Meta:
        model = Categoria
        fields = ('id', 'nombre', 'slug', 'descripcion')


class ProductoListSerializer(serializers.ModelSerializer):
    """
    Serializer para la VISTA DE LISTA (el catálogo general).
    Muestra información simplificada.
    """
    categoria = serializers.StringRelatedField()
    
    # Anidamos las opciones de precio para que el cliente vea los precios
    opciones = OpcionCompraSerializer(many=True, read_only=True)
    
    class Meta:
        model = Producto
        fields = (
            'id', 
            'nombre', 
            'slug', 
            'descripcion', 
            'categoria', 
            'es_configurable',
            'precio', # Precio para productos simples (ej. Torta)
            'opciones' # Lista de precios para productos configurables
        )


class ProductoDetailSerializer(serializers.ModelSerializer):
    """
    Serializer para la VISTA DE DETALLE (cuando el cliente hace clic).
    Muestra TODA la información para poder configurar el producto.
    """
    categoria = serializers.StringRelatedField()
    
    # Anidamos las opciones de precio (igual que en la lista)
    opciones = OpcionCompraSerializer(many=True, read_only=True)
    
    # ¡La clave! Anidamos las variedades PERMITIDAS para este producto
    variedades = VariedadSerializer(many=True, read_only=True)

    class Meta:
        model = Producto
        fields = (
            'id', 
            'nombre', 
            'slug', 
            'descripcion', 
            'categoria', 
            'es_configurable', 
            'unidades_base',     # ej. 50
            'limite_variedades', # ej. 3
            'opciones',          # La lista de [50 Unidades, 100 Unidades]
            'variedades'         # La lista de [Ave Pimentón, Camarón C., etc.]
        )

# ----------------------------------------------
# SERIALIZERS DE ENTRADA (CHECKOUT)
# ----------------------------------------------

class ConfiguracionBandejaInputSerializer(serializers.Serializer):
    """
    Recibe la configuración de UNA bandeja.
    Ej: { "numero_bandeja": 1, "variedades_ids": [1, 2, 3] }
    """
    numero_bandeja = serializers.IntegerField()
    variedades_ids = serializers.PrimaryKeyRelatedField(
        queryset=Variedad.objects.filter(disponible=True),
        many=True,
        source='variedades_elegidas' # Mapea 'variedades_ids' al campo del modelo
    )

class ItemPedidoInputSerializer(serializers.Serializer):
    """
    Recibe un item del carrito.
    Ej: { "opcion_compra_id": 5, "cantidad": 1, "bandejas": [...] }
    """
    opcion_compra_id = serializers.PrimaryKeyRelatedField(
        queryset=OpcionCompra.objects.filter(disponible=True),
        source='opcion_compra'
    )
    cantidad = serializers.IntegerField(min_value=1)
    bandejas = ConfiguracionBandejaInputSerializer(many=True, source='bandejas_configuradas')


class PedidoCreateSerializer(serializers.ModelSerializer):
    """
    El GRAN Serializer. Recibe todo el pedido, valida el calendario
    y crea los registros en la base de datos de forma segura.
    """
    items = ItemPedidoInputSerializer(many=True) # Lista de items anidados

    class Meta:
        model = Pedido
        fields = (
            'nombre_cliente', 'email_cliente', 'telefono',
            'direccion_entrega', 'comuna', 'referencia_entrega',
            'fecha_entrega', 'bloque_horario',
            'items' # Aquí viene el carrito
        )

    def validate(self, data):
        """
        PASO 1: VALIDACIONES DE NEGOCIO (Antes de crear nada)
        """
        fecha_entrega = data['fecha_entrega']
        items = data['items']
        config = ConfiguracionCalendario.load()

        # 1. Validar días de anticipación
        hoy = timezone.now().date()
        delta_dias = (fecha_entrega - hoy).days
        if delta_dias < config.dias_anticipacion_minimo:
            raise ValidationError(f"Debes hacer el pedido con al menos {config.dias_anticipacion_minimo} días de anticipación.")

        # 2. Validar Fecha Bloqueada (Feriados, Vacaciones)
        if FechaBloqueada.objects.filter(fecha=fecha_entrega).exists():
            bloqueo = FechaBloqueada.objects.get(fecha=fecha_entrega)
            raise ValidationError(f"No recibimos pedidos para esta fecha: {bloqueo.motivo}")

        # 3. CALCULAR CAPACIDAD (La lógica de los 800 + 200)
        
        # A. Calcular unidades del NUEVO pedido
        unidades_nuevas = 0
        for item in items:
            opcion = item['opcion_compra'] # DRF ya buscó el objeto en la BD
            cantidad = item['cantidad']
            # Si es configurable usa valor_unidades, si no, usa el del producto base?
            # En tu modelo actual OpcionCompra tiene valor_unidades. Usamos ese.
            unidades_nuevas += (opcion.valor_unidades * cantidad)

        # B. Calcular unidades YA RESERVADAS (Solo ABONADOS o PAGADOS)
        unidades_reservadas = 0
        pedidos_del_dia = Pedido.objects.filter(
            fecha_entrega=fecha_entrega,
            estado_pago__in=['ABONADO', 'PAGADO'] # ¡Ojo! No sumamos los PENDIENTES
        )
        
        # Sumamos las unidades de los pedidos existentes
        # (Esto requiere una consulta un poco avanzada, la simplifico aquí iterando)
        for pedido in pedidos_del_dia:
            for item_existente in pedido.items.all():
                unidades_reservadas += (item_existente.opcion_compra.valor_unidades * item_existente.cantidad)

        # C. Verificar disponibilidad
        limite_total = config.limite_unidades_diarias + config.buffer_exceso_unidades
        
        # Si ya nos pasamos del límite base, aplicamos la lógica estricta del buffer
        # (Tu regla: El cliente puede pedir SIEMPRE QUE no exceda el buffer total)
        if (unidades_reservadas + unidades_nuevas) > limite_total:
             raise ValidationError(f"Capacidad excedida para el {fecha_entrega}. Intenta con una fecha diferente o reduce la cantidad.")

        return data

    def create(self, validated_data):
        """
        PASO 2: CREACIÓN EN LA BASE DE DATOS
        Usamos transaction.atomic() para asegurar que se cree TODO o NADA.
        """
        items_data = validated_data.pop('items') # Sacamos los items para procesarlos aparte
        
        with transaction.atomic():
            # 1. Crear el Pedido
            pedido = Pedido.objects.create(
                **validated_data,
                estado_pago='PENDIENTE' # Siempre nace pendiente hasta que pague
            )
            
            monto_total_pedido = 0

            # 2. Crear los Items
            for item_data in items_data:
                opcion = item_data['opcion_compra']
                cantidad = item_data['cantidad']
                bandejas_data = item_data.pop('bandejas_configuradas') # Sacamos las bandejas
                
                # Calculamos precio del momento (Snapshot de precio)
                precio_unitario = opcion.precio
                subtotal_item = precio_unitario * cantidad
                monto_total_pedido += subtotal_item

                item_pedido = ItemPedido.objects.create(
                    pedido=pedido,
                    opcion_compra=opcion,
                    cantidad=cantidad,
                    precio_item=precio_unitario
                )

                # 3. Crear las Configuraciones de Bandeja
                for bandeja_data in bandejas_data:
                    variedades = bandeja_data.pop('variedades_elegidas')
                    
                    config_bandeja = ConfiguracionBandeja.objects.create(
                        item_pedido=item_pedido,
                        numero_bandeja=bandeja_data['numero_bandeja']
                    )
                    config_bandeja.variedades_elegidas.set(variedades)
            
            # 4. Actualizar el total del pedido
            pedido.monto_total = monto_total_pedido
            pedido.save()
            
            return pedido