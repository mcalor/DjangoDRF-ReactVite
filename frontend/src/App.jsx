import { useState, useEffect } from 'react'
import axios from 'axios'

function App() {
  const [mensaje, setMensaje] = useState("Esperando respuesta...")

  useEffect(() => {
    // FUNCIÓN PARA CONECTAR
    const obtenerDatos = async () => {
      try {
        // IMPORTANTE: Aquí debes poner una URL real de tu Django
        // Por ahora intentemos con la raíz a ver si Django nos saluda
        // O cambia esto por: 'http://127.0.0.1:8000/api/tus-productos/'
        const respuesta = await axios.get('http://127.0.0.1:8000/api/saludo/') 
        
        console.log("¡Django respondió!", respuesta)
        setMensaje("Conexión Exitosa: " + JSON.stringify(respuesta.data))
      } catch (error) {
        console.error("Error al conectar:", error)
        setMensaje("Error: No pude conectar con Django. Revisa la consola (F12)")
      }
    }

    obtenerDatos()
  }, [])

  return (
    <div style={{ padding: '50px', fontFamily: 'Arial' }}>
      <h1>Frontend (React) 🤝 Backend (Django)</h1>
      <div style={{ padding: '20px', backgroundColor: '#f0f0f0', borderRadius: '8px' }}>
        <h3>Estado de la conexión:</h3>
        <p>{mensaje}</p>
      </div>
    </div>
  )
}

export default App