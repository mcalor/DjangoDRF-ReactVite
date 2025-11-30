from django.db import models
from django.db.models.deletion import PROTECT

# --- Modelo de Categoría (Existente) ---
class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    descripcion = models.TextField()

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"

    def __str__(self):
        return self.nombre
    
class Variedad(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True, null=True, help_text="Descripción interna")
    disponible = models.BooleanField(default=True) 

    class Meta:
        verbose_name = "Variedad"
        verbose_name_plural = "Variedades"

    def __str__(self):
        return self.nombre

class Producto(models.Model):
    
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT)
    nombre = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    descripcion = models.TextField()
    disponible = models.BooleanField(default=True, help_text="Disponibilidad general del producto")
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)
    es_configurable = models.BooleanField(default=False, help_text="Marcar si el producto tiene variedades y opciones (ej. Canapés)")
    unidades_base = models.IntegerField(default=1, blank=True, null=True, help_text="Unidades por paquete base (ej. 50)")
    limite_variedades = models.IntegerField(default=1, blank=True, null=True, help_text="Nº de variedades a elegir por paquete base (ej. 3)")
    variedades = models.ManyToManyField(Variedad, blank=True, help_text="Variedades que el cliente puede elegir para este producto")
    precio = models.DecimalField(max_digits=10, decimal_places=0, default=0, help_text="Precio base. Usar 0 si el precio se define en Opciones de Compra.")
    stock = models.PositiveIntegerField(default=0, help_text="Stock base. Usar 0 si el stock se define en Opciones de Compra.")
    valor_unidades = models.PositiveIntegerField(default=10, help_text="Unidades de producción que gasta (para productos simples)")
    
    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ['nombre']

    def __str__(self):
        return self.nombre

class OpcionCompra(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name="opciones")
    nombre = models.CharField(max_length=100, help_text="Ej. '50 Unidades (1 Bandeja)'")
    precio = models.DecimalField(max_digits=10, decimal_places=0)
    multiplicador_paquete = models.IntegerField(default=1, help_text="Cuántos paquetes base incluye (ej. 1 para 50, 2 para 100)")
    stock = models.PositiveIntegerField(default=100)
    disponible = models.BooleanField(default=True)
    valor_unidades = models.PositiveIntegerField(default=50, help_text="Unidades de producción que gasta esta opción (ej. 50)")
    
    class Meta:
        verbose_name = "Opción de Compra"
        verbose_name_plural = "Opciones de Compra"
        ordering = ['producto', 'precio']

    def __str__(self):
        return f"{self.producto.nombre} - {self.nombre} (${self.precio})"

# --- 4. Modelos de Pedido ---

# --- MODELO PEDIDO (ACTUALIZADO CON TU LÓGICA) ---

class Pedido(models.Model):
    # Estados del pedido
    ESTADO_PAGO_CHOICES = [
        ('PENDIENTE', 'Pendiente de Abono'), # No reserva cupo
        ('ABONADO', 'Abonado (50%)'),        # SÍ reserva cupo
        ('PAGADO', 'Pagado Totalmente'),     # SÍ reserva cupo
        ('CANCELADO', 'Cancelado/Rechazado') # Libera cupo
    ]

    BLOQUE_HORARIO_CHOICES = [
        ('AM', 'Bloque AM (09:00 - 13:00)'),
        ('PM', 'Bloque PM (14:00 - 19:00)'),
    ]

    # Datos del Cliente
    nombre_cliente = models.CharField(max_length=100)
    email_cliente = models.EmailField()
    telefono = models.CharField(max_length=15)
    
    # Datos de Entrega (NUEVOS)
    direccion_entrega = models.CharField(max_length=255, help_text="Calle, número, depto")
    comuna = models.CharField(max_length=100, help_text="Ej. Viña del Mar, Valparaíso")
    referencia_entrega = models.CharField(max_length=255, blank=True, null=True, help_text="Ej. Portón negro, dejar en conserjería")
    
    # Datos de Logística
    fecha_entrega = models.DateField()
    bloque_horario = models.CharField(max_length=2, choices=BLOQUE_HORARIO_CHOICES, default='PM')
    
    # Datos Financieros
    estado_pago = models.CharField(max_length=10, choices=ESTADO_PAGO_CHOICES, default='PENDIENTE')
    monto_total = models.DecimalField(max_digits=10, decimal_places=0, default=0)
    monto_abonado = models.DecimalField(max_digits=10, decimal_places=0, default=0, help_text="Monto pagado hasta ahora")

    # Auditoría
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ['-fecha_entrega'] # Ordenar por fecha de entrega, no de creación

    def __str__(self):
        return f"Pedido #{self.id} - {self.nombre_cliente} ({self.get_estado_pago_display()})"


class ItemPedido(models.Model):
    """ Un item dentro del pedido (ej. 1 x "100 Canapés") """
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="items")
    opcion_compra = models.ForeignKey(OpcionCompra, on_delete=PROTECT) 
    cantidad = models.PositiveIntegerField(default=1) 
    precio_item = models.DecimalField(max_digits=10, decimal_places=0, 
                                    help_text="Precio de la OpcionCompra en el momento del pedido")

    class Meta:
        verbose_name = "Item de Pedido"
        verbose_name_plural = "Items de Pedidos"

    def __str__(self):
        return f"{self.cantidad} x {self.opcion_compra.nombre}"

    def get_subtotal(self):
        return self.cantidad * self.precio_item

class ConfiguracionBandeja(models.Model):
    """ Almacena las variedades específicas para UNA bandeja de un ItemPedido. """
    item_pedido = models.ForeignKey(ItemPedido, on_delete=models.CASCADE, related_name="bandejas_configuradas")
    numero_bandeja = models.PositiveIntegerField()
    variedades_elegidas = models.ManyToManyField(Variedad)

    class Meta:
        verbose_name = "Configuración de Bandeja"
        verbose_name_plural = "Configuraciones de Bandejas"
        unique_together = ('item_pedido', 'numero_bandeja') # No puede haber dos "Bandeja 1" para el mismo item

    def __str__(self):
        return f"Config para {self.item_pedido} - Bandeja #{self.numero_bandeja}"

class ConfiguracionCalendario(models.Model):
    """
    Almacena los límites de producción.
    USAREMOS UN PATRÓN SINGLETON: Solo debe existir 1 fila de esto.
    """
    limite_unidades_diarias = models.PositiveIntegerField(default=800, 
                                                        help_text="Límite base de unidades por día")
    buffer_exceso_unidades = models.PositiveIntegerField(default=300, 
                                                       help_text="Máximo exceso permitido sobre el límite base")
    dias_anticipacion_minimo = models.PositiveIntegerField(default=5,
                                                         help_text="Mínimo de días de anticipación para un pedido")

    class Meta:
        verbose_name = "Configuración del Calendario"
        verbose_name_plural = "Configuración del Calendario"

    def __str__(self):
        return "Configuración General del Calendario"

    # Esto fuerza a que siempre sea el objeto con ID=1
    def save(self, *args, **kwargs):
        self.pk = 1
        super(ConfiguracionCalendario, self).save(*args, **kwargs)

    @classmethod
    def load(cls):
        # Con esto, siempre podrás llamar a ConfiguracionCalendario.load()
        # y te traerá la fila 1, creándola si no existe.
        obj, created = cls.objects.get_or_create(pk=1)
        return obj
    
    # --- NUEVO MODELO: Para cerrar días manualmente ---
class FechaBloqueada(models.Model):
    fecha = models.DateField(unique=True, help_text="Fecha que quieres bloquear")
    motivo = models.CharField(max_length=100, default="Feriado / Cerrado", help_text="Ej. Vacaciones, Mantención")
    
    class Meta:
        verbose_name = "Fecha Bloqueada"
        verbose_name_plural = "Fechas Bloqueadas"
        ordering = ['fecha']

    def __str__(self):
        return f"{self.fecha} - {self.motivo}"