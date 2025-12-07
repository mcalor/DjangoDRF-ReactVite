# Sistema E-commerce y Agendamiento - Sabor Emilia

Este repositorio aloja el código fuente de una plataforma de comercio electrónico desarrollada con una arquitectura **Headless** (Backend y Frontend desacoplados).

El proyecto se centra en la gestión de catálogos, la administración de pedidos con agendamiento de entregas (bloques de fecha y hora) y la integración de herramientas administrativas para la carga masiva de datos.

## Arquitectura del Sistema

La solución implementa el patrón de diseño **MVC** distribuido en una arquitectura cliente-servidor:

* **Backend (API REST):** Construido con **Django REST Framework**. Gestiona la lógica de negocio, validaciones de agendamiento y persistencia de datos.
* **Frontend (Cliente):** SPA desarrollada en **React (Vite)**. Consume los endpoints de la API para presentar el catálogo y gestionar el carrito de compras.

## Tecnologías Utilizadas

**Backend**
* Python 3.10+
* Django 4.2
* Django REST Framework (DRF)
* `pandas` / `openpyxl` (Para procesamiento de archivos Excel)
* SQLite3 (Entorno de desarrollo actual, con proyección a PostgreSQL)

**Frontend**
* React 18
* Vite
* Axios (Cliente HTTP)
* CSS Modules / Estilos personalizados

## Funcionalidades Clave

### 1. Gestión de Pedidos y Agendamiento
* Sistema de selección de bloques horarios para entregas.
* Validación de fechas disponibles en tiempo real desde la API.

### 2. Administración de Catálogo (Back-office)
* Panel administrativo de Django personalizado.
* **Carga Masiva:** Funcionalidad para importar y exportar listados de productos mediante hojas de cálculo (Excel), facilitando la actualización de stock y precios.

### 3. API RESTful
* Endpoints probados y documentados para la comunicación completa entre el cliente y el servidor.
* Serializadores optimizados para el manejo de relaciones entre productos y categorías.

## Estado del Proyecto y Roadmap

El proyecto se encuentra en una fase avanzada de desarrollo (Beta), con el núcleo lógico (Backend/API) finalizado al 100%.

**Implementado:**
* [x] Estructura de base de datos y modelos.
* [x] API REST completa y testeada.
* [x] Lógica de agendamiento de pedidos.
* [x] Importación/Exportación de Excel en Admin.

**En Desarrollo (Próximos pasos):**
* [ ] Integración de pasarela de pagos (WebPay/Stripe).
* [ ] Refinamiento de UI/UX en el Frontend (Estilización final).
* [ ] Despliegue en producción (Vercel para Frontend, Railway/Render para Backend).
* [ ] Migración de base de datos a PostgreSQL o integración con Supabase/Firebase.

## Configuración Local

### Backend

cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

### Frontend

cd frontend
npm install
npm run dev

Autor: Miguel Calderón Lorca
