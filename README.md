# TechContent Hub - Plataforma de Gestión de Contenido Digital

Una plataforma integral de gestión de contenido digital basada en Django que conecta creadores de contenido, marcas y agencias para campañas de marketing digital. La plataforma gestiona usuarios, campañas, contenido, métricas, pagos y notificaciones por email con soporte multitenancy.

## 🚀 Características

### Características Core (Implementadas)
- ✅ **Sistema de Autenticación JWT**: Autenticación segura con acceso basado en roles
- ✅ **Arquitectura Multi-tenant**: Framework Django Sites para múltiples tenants
- ✅ **Gestión de Usuarios**: Tres tipos de usuarios (Creator, Brand, Administrator)
- ✅ **Gestión de Campañas**: Ciclo de vida completo de campañas con gestión de estados
- ✅ **Gestión de Contenido**: Creación de contenido, flujo de aprobación y categorización
- ✅ **Integración Elasticsearch**: Almacenamiento y agregación de métricas de contenido en tiempo real
- ✅ **Configuración de Empresa**: Configuraciones personalizables de tenant y branding
- ✅ **Configuración de Email**: Configuración multi-SMTP por tenant
- ✅ **Soporte Docker**: Containerización completa con Docker Compose

### Características Plus (Opcionales)
- ✅ **Cache Redis**: Optimización de rendimiento con Redis
- ✅ **Tareas Celery**: Procesamiento de tareas en segundo plano
- ✅ **Métricas Avanzadas**: Métricas agregadas de campañas y creadores
- ✅ **Documentación API**: Documentación Swagger/OpenAPI

## 🏗️ Arquitectura

### Stack Tecnológico
- **Backend**: Django 4.2.16 con Django REST Framework
- **Base de Datos**: PostgreSQL (SQLite para desarrollo)
- **Búsqueda y Análisis**: Elasticsearch 7.17.9
- **Cache y Message Broker**: Redis 7
- **Autenticación**: JWT (Simple JWT)
- **Containerización**: Docker & Docker Compose
- **Documentación API**: DRF Spectacular (Swagger)

### Estructura del Proyecto
```
techcontent-hub/
├── api/                          # Aplicaciones API
│   ├── authentication/           # Autenticación JWT
│   ├── users/                   # Gestión de usuarios
│   ├── companies/               # Gestión de empresas/tenants
│   ├── campaigns/               # Gestión de campañas
│   ├── content/                 # Gestión de contenido
│   ├── metrics/                 # Métricas de contenido (Elasticsearch)
│   └── email/                   # Gestión de email
├── core/                        # Modelos core y lógica de negocio
├── integrations/                # Integraciones con servicios externos
│   ├── elasticsearch/          # Modelos y utilidades de Elasticsearch
│   ├── redis/                  # Utilidades de Redis
│   └── email_integration/      # Integración de servicios de email
├── config/                     # Archivos de configuración
├── docker/                     # Configuración Docker
├── requirements.txt            # Dependencias Python
├── docker-compose.yml          # Configuración Docker Compose
└── README.md                   # Este archivo
```

## 📊 Modelos de Base de Datos

### Modelos Core con Relaciones

#### Relaciones 1:1
- **UserProfile ↔ User**: Información extendida del usuario
- **CompanyConfig ↔ Company**: Configuración del tenant
- **EmailConfig ↔ Company**: Configuración SMTP por tenant

#### Relaciones 1:N  
- **Company → Campaign**: Las empresas pueden tener múltiples campañas
- **Campaign → Content**: Las campañas pueden tener múltiples contenidos
- **User → Content**: Los usuarios pueden crear múltiples contenidos

#### Relaciones N:N
- **Campaign ↔ Creator**: Múltiples creadores por campaña
- **Content ↔ Category**: Múltiples categorías por contenido
- **User ↔ Company**: Los usuarios pueden pertenecer a múltiples empresas

### Gestión de Estados de Campaña
- **Draft (1)**: Solo las marcas pueden crear campañas en este estado
- **Active (2)**: Solo los admins pueden activar campañas
- **Paused (3)**: Solo los admins pueden pausar campañas  
- **Finished (4)**: Solo los admins pueden finalizar campañas

### Reglas de Negocio
- Los creadores solo pueden ser agregados a campañas activas
- Solo las campañas activas pueden recibir contenido subido
- Las marcas solo pueden crear campañas en borrador
- Solo los admins pueden cambiar estados de campañas

## 🔌 Endpoints de la API

### Endpoints Core (Requeridos)

#### Autenticación
- `POST /api/auth/login/` - Inicio de sesión de usuario
- `POST /api/auth/register/` - Registro de usuario
- `GET /api/auth/profile/` - Obtener perfil de usuario
- `POST /api/auth/logout/` - Cerrar sesión de usuario
- `POST /api/auth/token/refresh/` - Refrescar token JWT

#### Métricas de Contenido (Elasticsearch)
- `POST /api/metrics/content/{content_id}/` - Subir métricas de contenido
- `PUT /api/metrics/content/{content_id}/` - Actualizar métricas de contenido  
- `GET /api/metrics/content/{content_id}/` - Obtener métricas de contenido

### Endpoints Plus (Opcionales)
- `GET /api/metrics/campaign/{campaign_id}/` - Métricas agregadas de campaña
- `GET /api/metrics/creator/{creator_id}/` - Métricas agregadas de creador

## 🐳 Configuración Docker

### Prerrequisitos
- Docker
- Docker Compose

### Inicio Rápido
```bash
# Clonar el repositorio
git clone <repository-url>
cd techcontent-hub

# Construir e iniciar servicios
docker compose up --build

# La aplicación estará disponible en:
# - Aplicación Web: http://localhost:8000
# - Documentación API: http://localhost:8000/api/docs/
# - Elasticsearch: http://localhost:9200
# - PostgreSQL: localhost:5432
```

### Servicios
- **web**: Aplicación Django (Puerto 8000)
- **db**: Base de datos PostgreSQL (Puerto 5432)
- **redis**: Cache Redis y message broker (Puerto 6379)
- **elasticsearch**: Elasticsearch para métricas (Puerto 9200)
- **celery**: Worker Celery para tareas en segundo plano
- **celery-beat**: Scheduler Celery

## 🛠️ Configuración para Desarrollo Local

### Prerrequisitos
- Python 3.11+
- PostgreSQL (opcional, se usa SQLite por defecto)
- Redis (opcional)
- Elasticsearch (opcional)

### Instalación
```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar migraciones
python manage.py migrate

# Crear superusuario
python manage.py createsuperuser

# Iniciar servidor de desarrollo
python manage.py runserver
```

## 📡 Integración con Elasticsearch

### Estructura del Documento de Métricas de Contenido
```json
{
  "content_id": "uuid_of_content",
  "campaign_id": "uuid_of_campaign", 
  "creator_id": "uuid_of_creator",
  "company_id": "uuid_of_company",
  "site_id": "site_id",
  "metrics": {
    "views": 1500,
    "likes": 250,
    "shares": 75,
    "comments": 45
  },
  "content_info": {
    "title": "Content Title",
    "type": "video",
    "url": "https://example.com/content"
  },
  "timestamp": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

### Permisos de Métricas
- **Admin**: Puede subir/actualizar métricas para cualquier contenido
- **Creator**: Solo puede subir/actualizar métricas para su propio contenido
- **Brand**: Acceso de solo lectura a métricas

## 🔧 Configuración

### Variables de Entorno

Para **desarrollo local** (crea un archivo `.env`):
```bash
# Django Configuration
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Configuration (SQLite para desarrollo local)
# DB_HOST=  # Comentar para usar SQLite

# Redis Configuration (opcional para desarrollo)
REDIS_URL=redis://127.0.0.1:6379/1

# Elasticsearch Configuration (opcional para desarrollo)
ELASTICSEARCH_URL=localhost:9200

# Celery Configuration (opcional para desarrollo)
CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0
```

Para **Docker** (las variables se configuran en `docker-compose.yml`):
```bash
# Django Configuration
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

# Database Configuration (PostgreSQL en Docker)
DB_NAME=techcontent_hub
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=db
DB_PORT=5432

# Redis Configuration
REDIS_URL=redis://redis:6379/1

# Elasticsearch Configuration
ELASTICSEARCH_URL=elasticsearch:9200

# Celery Configuration
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0
```

### Configuración de Empresa (Requerida)
Cada tenant debe configurar:
- **Requerido**: name, primary_logo_url, favicon_url, resume_banner_url, send_email
- **Opcional**: secondary_logo_url, mobile_logo_url, colores de marca, currency, language, country

## 🧪 Datos de Prueba

### Usuarios de Prueba
- **Creator**: `creator@test.com` / `password123`
- **Brand**: `brand@test.com` / `password123`  
- **Admin**: `admin@test.com` / `password123`

### Empresas de Prueba
- **TechCorp**: Empresa de tecnología
- **FashionBrand**: Marca de moda
- **FoodChain**: Cadena de restaurantes

### Campañas de Prueba
- **TechCorp - App Launch**: Estado borrador
- **FashionBrand - Summer Collection**: Estado activo
- **FoodChain - Delivery**: Estado pausado

## 📚 Documentación de la API

### Swagger UI
- **Desarrollo**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/

### Autenticación
Todos los endpoints de la API requieren autenticación JWT excepto:
- Registro de usuario
- Inicio de sesión de usuario
- Refrescar token

### Ejemplos de Uso de la API

#### Inicio de Sesión
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "creator@test.com", "password": "password123"}'
```

#### Subir Métricas de Contenido
```bash
curl -X POST http://localhost:8000/api/metrics/content/{content_id}/ \
  -H "Authorization: Bearer {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "metrics": {
      "views": 1500,
      "likes": 250,
      "shares": 75,
      "comments": 45
    }
  }'
```

## 📁 Archivos de Configuración

### .gitignore
El proyecto incluye un `.gitignore` completo que excluye:
- **Archivos Python**: `__pycache__/`, `*.pyc`, `*.pyo`
- **Entornos virtuales**: `venv/`, `env/`, `.venv/`
- **Archivos sensibles**: `.env`, `*.env`, `config.env`
- **Base de datos local**: `*.sqlite3`, `db.sqlite3`
- **Archivos estáticos**: `staticfiles/`, `media/`
- **Logs**: `logs/`, `*.log`
- **IDE**: `.vscode/`, `.idea/`, `*.swp`
- **OS**: `.DS_Store`, `Thumbs.db`

### .dockerignore
Optimiza el contexto de build de Docker excluyendo:
- **Archivos de desarrollo**: `venv/` (186MB), `__pycache__/` (45MB)
- **Archivos estáticos**: `staticfiles/` (5.2MB)
- **Documentación**: `*.md`, `docs/`
- **Configuración local**: `.env`, `local_settings.py`
- **Archivos de testing**: `.pytest_cache/`, `.coverage`

**Beneficio**: Reduce el contexto de Docker de ~192MB a ~1MB, acelerando significativamente el build.

## 🚀 Despliegue

### Consideraciones para Producción
1. Configurar `DEBUG=False`
2. Configurar un `SECRET_KEY` adecuado
3. Configurar SSL/HTTPS
4. Configurar ajustes adecuados de base de datos
5. Configurar Redis para cache
6. Configurar cluster de Elasticsearch
7. Configurar logging adecuado
8. Configurar ajustes de email

## 🤝 Contribución

1. Hacer fork del repositorio
2. Crear una rama de feature
3. Hacer los cambios
4. Agregar tests si aplica
5. Enviar pull request

## 📄 Licencia

Este proyecto está licenciado bajo la Licencia MIT.

## 🆘 Soporte

Para soporte y preguntas, crear un issue en el repositorio.

---

**TechContent Hub** - Conectando creadores, marcas y agencias para campañas de marketing digital exitosas.

