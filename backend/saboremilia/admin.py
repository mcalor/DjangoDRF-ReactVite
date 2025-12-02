from django.contrib import admin
from django.utils.html import format_html
from import_export.admin import ImportExportModelAdmin
from .models import (
    Categoria, 
    Variedad, 
    Producto, 
    OpcionCompra, 
    Pedido, 
    ItemPedido, 
    ConfiguracionBandeja,
    ConfiguracionCalendario,
    FechaBloqueada
)

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'slug')
    prepopulated_fields = {'slug': ('nombre',)}
    search_fields = ('nombre',)

@admin.register(Variedad)
class VariedadAdmin(ImportExportModelAdmin):
    list_display = ('nombre', 'disponible')
    list_editable = ('disponible',)
    search_fields = ('nombre',)


class OpcionCompraInline(admin.TabularInline):
    model = OpcionCompra
    extra = 1 
    fields = ('nombre', 'precio', 'multiplicador_paquete', 'valor_unidades', 'stock', 'disponible')

@admin.register(OpcionCompra)
class OpcionCompraAdmin(ImportExportModelAdmin):
    # Esto te permitirá ver la lista completa de todos los precios de todos los productos
    list_display = ('producto', 'nombre', 'precio', 'valor_unidades', 'disponible')
    list_filter = ('producto', 'disponible')
    search_fields = ('producto__nombre', 'nombre')
    # Habilitamos import/export
    resource_class = None

@admin.register(Producto)
class ProductoAdmin(ImportExportModelAdmin): 
    list_display = ('nombre', 'categoria', 'es_configurable', 'disponible', 'unidades_base', 'limite_variedades')
    list_filter = ('disponible', 'categoria', 'es_configurable')
    list_editable = ('disponible', 'es_configurable')
    
    prepopulated_fields = {'slug': ('nombre',)}
    search_fields = ('nombre', 'descripcion')
    inlines = [OpcionCompraInline]
    filter_horizontal = ('variedades',) 

# class ConfiguracionBandejaInline(admin.TabularInline):
#     model = ConfiguracionBandeja
#     extra = 0 
#     readonly_fields = ('numero_bandeja',)
#     filter_horizontal = ('variedades_elegidas',)


# class ItemPedidoInline(admin.TabularInline):
#     model = ItemPedido
#     extra = 0 
#     readonly_fields = ('opcion_compra', 'cantidad', 'precio_item')
#     inlines = [ConfiguracionBandejaInline] 

class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    
    # Mostramos la info básica y agregamos nuestra columna personalizada 'ver_variedades'
    fields = ('opcion_compra', 'cantidad', 'precio_item', 'ver_variedades')
    readonly_fields = ('opcion_compra', 'cantidad', 'precio_item', 'ver_variedades')

    def ver_variedades(self, obj):
        """
        Esta función busca las bandejas asociadas a este item 
        y crea un texto HTML bonito para mostrarlo.
        """
        # Obtenemos todas las bandejas de este item
        bandejas = obj.bandejas_configuradas.all().order_by('numero_bandeja')
        
        if not bandejas:
            return "Sin variedades seleccionadas"

        html_content = []
        
        for bandeja in bandejas:
            # Sacamos los nombres de los sabores
            nombres_sabores = [v.nombre for v in bandeja.variedades_elegidas.all()]
            sabores_str = ", ".join(nombres_sabores)
            
            # Creamos una línea de texto por bandeja
            html_content.append(
                f"<strong>Bandeja #{bandeja.numero_bandeja}:</strong> {sabores_str}"
            )
            
        # Unimos todo con saltos de línea HTML (<br>)
        return format_html("<br>".join(html_content))

    ver_variedades.short_description = "Variedades por Bandeja"

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    # 1. Columnas que ves en la lista principal
    list_display = (
        'id', 
        'nombre_cliente', 
        'fecha_entrega', 
        'bloque_horario', 
        'estado_pago', 
        'monto_total'
    )
    
    # 2. Filtros laterales (Ahora con estado de pago y bloque)
    list_filter = ('fecha_entrega', 'estado_pago', 'bloque_horario', 'fecha_creacion')
    
    # 3. Barra de búsqueda
    search_fields = ('nombre_cliente', 'email_cliente', 'id', 'telefono')
    
    # 4. Organización visual dentro del pedido (Fieldsets)
    fieldsets = (
        ('Información del Cliente', {
            'fields': ('nombre_cliente', 'email_cliente', 'telefono')
        }),
        ('Datos de Entrega', {
            'fields': ('fecha_entrega', 'bloque_horario', 'direccion_entrega', 'comuna', 'referencia_entrega')
        }),
        ('Estado Financiero', {
            'fields': ('estado_pago', 'monto_total', 'monto_abonado')
        }),
        ('Fechas de Registro', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            # Ocultamos la clase para que no ocupe mucho espacio
            'classes': ('collapse',) 
        }),
    )

    # Campos que no se deben editar manualmente para evitar errores (opcional)
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion')

    # Tus items del pedido
    inlines = [ItemPedidoInline]

@admin.register(ConfiguracionCalendario)
class ConfiguracionCalendarioAdmin(admin.ModelAdmin):
    list_display = ('limite_unidades_diarias', 'buffer_exceso_unidades', 'dias_anticipacion_minimo')

   
    def has_add_permission(self, request):
        return False

    
    def has_delete_permission(self, request, obj=None):
        return False
    
@admin.register(FechaBloqueada)
class FechaBloqueadaAdmin(admin.ModelAdmin):
    list_display = ('fecha', 'motivo')
    search_fields = ('fecha', 'motivo')