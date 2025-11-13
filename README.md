# CrossGame API - FastAPI + Firestore

API REST construida con **FastAPI** y **Google Cloud Firestore** para acceder a los datos del proyecto CrossGame.

## 📋 Características

- ✅ API RESTful con endpoints GET para 3 colecciones (games, prices, usuarios)
- ✅ Conexión a Google Cloud Firestore
- ✅ Manejo de errores robusto
- ✅ CORS habilitado para acceso desde cualquier origen
- ✅ Documentación automática interactiva (Swagger UI)
- ✅ Health check endpoint
- ✅ Configuración mediante variables de entorno

## 📦 Requisitos Previos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Cuenta de Google Cloud con proyecto "CrossGame" configurado
- Archivo de credenciales JSON de Google Cloud

## 🚀 Instalación

### 1. Clonar o descargar el proyecto

```bash
cd crossgameBackend
```

### 2. Crear entorno virtual (recomendado)

**En Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**En macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

## 🔐 Configuración de Credenciales

### 1. Obtener credenciales de Google Cloud

1. Ir a [Google Cloud Console](https://console.cloud.google.com/)
2. Seleccionar el proyecto "CrossGame"
3. Ir a: **APIs & Services** → **Service Accounts**
4. Crear o seleccionar una cuenta de servicio
5. Crear una nueva clave JSON:
   - **Create Key** → **JSON**
   - Se descargará un archivo JSON con las credenciales
6. Guardar el archivo en la carpeta del proyecto (ej: `credentials/crossgame-credentials.json`)

### 2. Configurar variables de entorno

1. Copiar el archivo `.env.example` a `.env`:
   ```bash
   cp .env.example .env
   ```

2. Editar el archivo `.env` y actualizar la ruta del archivo de credenciales:
   ```
   GOOGLE_APPLICATION_CREDENTIALS=./credentials/crossgame-credentials.json
   ```

**Nota:** El archivo `.env` debe estar en la carpeta raíz del proyecto.

## 🏃 Ejecutar la API

```bash
python main.py
```

La API estará disponible en: **http://localhost:8000**

Documentación interactiva (Swagger): **http://localhost:8000/docs**

## 📚 Endpoints Disponibles

### Health Check
- **GET** `/health` - Verificar estado de la API y conexión a Firestore

### Games (Juegos)

- **GET** `/games` - Obtener todos los juegos (datos crudos desde Firestore)
  ```
  GET http://localhost:8000/games
  ```

- **GET** `/games/{id}` - Obtener un juego específico por ID (datos crudos)
  ```
  GET http://localhost:8000/games/game123
  ```

Nota: Además de los endpoints crudos anteriores, se han añadido endpoints que devuelven los juegos mapeados al formato que espera el frontend (campos: id, title, genres, platforms, languages, image, price, rating, description). Estos endpoints no reemplazan los crudos; son una vista adicional.

- **GET** `/frontend/games` - Obtener todos los juegos mapeados para el frontend
  ```
  GET http://localhost:8000/frontend/games
  ```
  Response (ejemplo simplificado):
  ```json
  {
    "success": true,
    "count": 1,
    "data": [
      {
        "id": 10035,
        "title": "Hitman",
        "genres": ["Action","Shooter","Simulation"],
        "platforms": ["PlayStation 4","Linux","macOS","PC","Xbox One"],
        "languages": ["Francés","Chino","Español","Portugués"],
        "image": "https://...jpg",
        "price": 0,
        "rating": 3.93,
        "description": "Hitman is a six episodes game..."
      }
    ]
  }
  ```

- **GET** `/frontend/games/{id}` - Obtener un juego mapeado para el frontend
  ```
  GET http://localhost:8000/frontend/games/10035
  ```
  Response (ejemplo):
  ```json
  {
    "success": true,
    "data": {
      "id": 10035,
      "title": "Hitman",
      "genres": [...],
      "platforms": [...],
      "languages": [...],
      "image": "...",
      "price": 0,
      "rating": 3.93,
      "description": "..."
    }
  }
  ```

### Prices (Precios)
- **GET** `/prices` - Obtener todos los precios
- **GET** `/prices/{id}` - Obtener un precio específico por ID

### Usuarios
- **GET** `/usuarios` - Obtener todos los usuarios
- **GET** `/usuarios/{id}` - Obtener un usuario específico por ID

## 🧪 Ejemplos de Uso

### Con cURL
```bash
# Obtener todos los juegos
curl http://localhost:8000/games

# Obtener un juego específico
curl http://localhost:8000/games/game123

# Verificar estado
curl http://localhost:8000/health
```

### Con Python Requests
```python
import requests

# Obtener todos los juegos
response = requests.get('http://localhost:8000/games')
games = response.json()
print(games['data'])

# Obtener un juego específico
response = requests.get('http://localhost:8000/games/game123')
if response.status_code == 200:
    game = response.json()['data']
    print(game)
else:
    print(f"Error: {response.status_code}")
```

### Con JavaScript/Fetch
```javascript
// Obtener todos los juegos
fetch('http://localhost:8000/games')
  .then(response => response.json())
  .then(data => console.log(data.data))
  .catch(error => console.error('Error:', error));

// Obtener un juego específico
fetch('http://localhost:8000/games/game123')
  .then(response => response.json())
  .then(data => console.log(data.data))
  .catch(error => console.error('Error:', error));
```

## 🔄 Códigos de Respuesta HTTP

| Código | Significado |
|--------|------------|
| 200 | OK - Solicitud exitosa |
| 404 | Not Found - Documento no encontrado |
| 500 | Server Error - Error interno del servidor |

## 🛠️ Solución de Problemas

### Error: "GOOGLE_APPLICATION_CREDENTIALS no está configurada"
- Asegúrate de que el archivo `.env` existe en la carpeta raíz
- Verifica que contiene la ruta correcta al archivo de credenciales JSON

### Error: "Archivo de credenciales no encontrado"
- Verifica la ruta del archivo JSON
- Asegúrate de que el archivo existe en esa ubicación
- Los paths relativos se resuelven desde la carpeta raíz del proyecto

### Error: "Error al conectar a Firestore"
- Verifica que el archivo JSON de credenciales es válido
- Confirma que el proyecto en las credenciales es "CrossGame"
- Asegúrate de que la cuenta de servicio tiene permisos para leer Firestore

### La API inicia pero los endpoints retornan error
- Verifica que las colecciones existen en Firestore: `games`, `prices`, `usuarios`
- Comprueba los permisos de la cuenta de servicio en Firestore Security Rules
- Revisa los logs de la consola para mensajes de error más detallados

## 📁 Estructura del Proyecto

```
crossgameBackend/
├── main.py                      # Archivo principal de FastAPI
├── requirements.txt             # Dependencias de Python
├── .env.example                 # Ejemplo de variables de entorno
├── .env                         # Variables de entorno (no incluir en git)
├── credentials/
│   └── crossgame-credentials.json  # Archivo JSON de credenciales (no incluir en git)
└── README.md                    # Este archivo
```

## 🔒 Seguridad

### Recomendaciones para Producción

1. **CORS**: Modificar `allow_origins=["*"]` en `main.py` para especificar solo los orígenes permitidos
2. **Autenticación**: Implementar autenticación (JWT, API Keys)
3. **Variables de entorno**: Nunca incluir archivos `.env` o credenciales en control de versiones
4. **HTTPS**: Usar HTTPS en lugar de HTTP
5. **Rate limiting**: Implementar limitación de velocidad (rate limiting)
6. **Validación**: Agregar validación adicional de datos de entrada

### Archivo .gitignore

```
# Variables de entorno
.env
.env.local
.env.*.local

# Credenciales
credentials/
*.json

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
pip-wheel-metadata/
*.egg-info/
.installed.cfg
*.egg

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db
```

## 📝 Variables de Entorno

| Variable | Descripción | Valor por Defecto |
|----------|-------------|------------------|
| `GOOGLE_APPLICATION_CREDENTIALS` | Ruta al archivo JSON de credenciales | Requerido |
| `API_HOST` | Host en el que escucha la API | 0.0.0.0 |
| `API_PORT` | Puerto en el que escucha la API | 8000 |
| `API_RELOAD` | Recargar servidor al cambiar archivos | true |

## 📖 Documentación Adicional

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Firebase Admin Python SDK](https://firebase.google.com/docs/admin/setup?hl=es)
- [Google Cloud Firestore](https://cloud.google.com/firestore/docs?hl=es)

## 👨‍💻 Autor

API desarrollada para el proyecto **CrossGame**

## 📄 Licencia

Este proyecto está bajo licencia MIT.

## 🤝 Contribuciones

Si encuentras problemas o tienes sugerencias, por favor crea un issue o un pull request.
