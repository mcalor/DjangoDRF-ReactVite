import { useState, useEffect } from 'react'
import axios from 'axios'

function App() {
  const [productos, setProductos] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const obtenerProductos = async () => {
      try {
        // Petición a tu API Django
        // const respuesta = await axios.get('http://127.0.0.1:8000/api/productos/')
        const respuesta = await axios.get('http://192.168.1.77:8000/api/productos/')
        
        setProductos(respuesta.data)
        setLoading(false)
      } catch (err) {
        console.error("Error conectando al backend:", err)
        setError("No pudimos cargar los productos. Asegúrate de que Django esté corriendo.")
        setLoading(false)
      }
    }
    obtenerProductos()
  }, [])

  // Función auxiliar para formatear dinero (CLP)
  const formatoDinero = (valor) => {
    return new Intl.NumberFormat('es-CL', { style: 'currency', currency: 'CLP' }).format(valor)
  }

  // Lógica inteligente de precios basada en tus modelos
  const obtenerPrecioDisplay = (producto) => {
    // Caso 1: Producto configurable (tiene Opciones de Compra)
    if (producto.es_configurable && producto.opciones.length > 0) {
      // Buscamos el precio más bajo entre todas las opciones
      const precios = producto.opciones.map(op => parseFloat(op.precio))
      const precioMinimo = Math.min(...precios)
      return `Desde ${formatoDinero(precioMinimo)}`
    }
    
    // Caso 2: Producto simple (usa el precio base del modelo Producto)
    return formatoDinero(producto.precio)
  }

  return (
    <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '20px', fontFamily: 'Arial, sans-serif' }}>
      
      {/* Encabezado */}
      <header style={{ textAlign: 'center', marginBottom: '40px' }}>
        <h1 style={{ color: '#2c3e50', fontSize: '2.5rem' }}>👩‍🍳 Sabor Emilia</h1>
        <p style={{ color: '#7f8c8d' }}>Catálogo de Delicias</p>
      </header>

      {/* Mensajes de Estado */}
      {loading && <p style={{ textAlign: 'center' }}>Cargando el horno...</p>}
      {error && <div style={{ background: '#ffcccc', color: 'red', padding: '10px', borderRadius: '5px', textAlign: 'center' }}>{error}</div>}

      {/* GRILLA DE PRODUCTOS */}
      <div style={{ 
        display: 'grid', 
        gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', 
        gap: '30px' 
      }}>
        
        {productos.map((producto) => (
          <div key={producto.id} style={{ 
            border: '1px solid #e0e0e0', 
            borderRadius: '12px', 
            overflow: 'hidden',
            boxShadow: '0 4px 6px rgba(0,0,0,0.05)',
            transition: 'transform 0.2s',
            background: 'white'
          }}>
            
            {/* Placeholder de imagen (Como tu modelo aún no tiene fotos, uso esto) */}
            <div style={{ height: '200px', background: '#ecf0f1', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#bdc3c7' }}>
              <span>📷 Sin Imagen</span>
            </div>

            <div style={{ padding: '20px' }}>
              {/* Categoría pequeña arriba */}
              <span style={{ fontSize: '0.8rem', color: '#e67e22', fontWeight: 'bold', textTransform: 'uppercase' }}>
                {producto.categoria}
              </span>

              {/* Nombre del Producto */}
              <h3 style={{ margin: '10px 0', color: '#2c3e50' }}>{producto.nombre}</h3>
              
              {/* Descripción corta */}
              <p style={{ fontSize: '0.9rem', color: '#7f8c8d', lineHeight: '1.4', height: '40px', overflow: 'hidden' }}>
                {producto.descripcion}
              </p>

              {/* Precio Inteligente */}
              <div style={{ marginTop: '15px', fontSize: '1.2rem', fontWeight: 'bold', color: '#27ae60' }}>
                {obtenerPrecioDisplay(producto)}
              </div>

              {/* Botón (Decorativo por ahora) */}
              <button style={{ 
                width: '100%', 
                padding: '10px', 
                marginTop: '15px', 
                background: '#3498db', 
                color: 'white', 
                border: 'none', 
                borderRadius: '6px', 
                cursor: 'pointer',
                fontWeight: 'bold'
              }}>
                Ver Detalles
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default App