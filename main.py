"""
FastAPI application for CrossGame - Firestore backend
Conecta a Google Cloud Firestore y proporciona endpoints para acceder a datos de:
- games
- prices
- usuarios
"""

import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import firebase_admin
from firebase_admin import credentials, firestore

# Cargar variables de entorno
load_dotenv()

# Variables globales
db = None

# Configuración de credenciales
def initialize_firebase():
    """Inicializa la conexión a Firebase/Firestore"""
    global db
    
    cred_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
    
    if not cred_path:
        raise RuntimeError(
            "GOOGLE_APPLICATION_CREDENTIALS no está configurada. "
            "Por favor, configura la variable de entorno con la ruta al archivo de credenciales JSON."
        )
    
    if not os.path.exists(cred_path):
        raise FileNotFoundError(
            f"Archivo de credenciales no encontrado: {cred_path}"
        )
    
    try:
        # Verificar si Firebase ya está inicializado
        if not firebase_admin._apps:
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
        
        db = firestore.Client(database="crossgame-db")
        print("✓ Conexión a Firestore establecida correctamente en base de datos: crossgame-db")
        return db
    except Exception as e:
        raise RuntimeError(f"Error al conectar a Firestore: {str(e)}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Contexto de vida de la aplicación
    Se ejecuta al iniciar y finalizar
    """
    # Startup
    try:
        initialize_firebase()
        print("Aplicación iniciada correctamente")
    except Exception as e:
        print(f"Error durante el startup: {e}")
        raise
    
    yield
    
    # Shutdown
    print("Aplicación cerrando...")


# Crear aplicación FastAPI
app = FastAPI(
    title="CrossGame API",
    description="API para acceder a datos de CrossGame desde Firestore",
    version="1.0.0",
    lifespan=lifespan
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar origins específicos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== UTILIDADES ====================

def doc_to_dict(doc):
    """Convierte un documento de Firestore a diccionario con el ID incluido"""
    data = doc.to_dict()
    if data is None:
        return None
    data['_id'] = doc.id  # Incluir el ID del documento
    return data


# ------------------ MAPEOS PARA FRONTEND ------------------
def map_game_to_frontend(game_dict: dict, price_map: dict | None = None) -> dict:
    """Mapea un documento de `games` desde Firestore a la forma que espera el frontend.

    Campos objetivo:
      id: number
      title: string
      genres: string[]
      platforms: string[]
      languages: string[]
      image: string
      price: number|null
      rating: number|null
      description: string
    """
    # id: preferir 'id' (numérico) luego '_id'
    id_val = None
    try:
        raw_id = game_dict.get('id') if game_dict.get('id') is not None else game_dict.get('_id')
        if raw_id is not None:
            try:
                id_val = int(raw_id)
            except Exception:
                # dejar como string si no convierte
                id_val = raw_id
    except Exception:
        id_val = game_dict.get('_id')

    title = game_dict.get('nombre') or game_dict.get('title') or ''
    genres = game_dict.get('generos') or []
    platforms = game_dict.get('plataformas_compatibles') or game_dict.get('plataformas') or []
    languages = game_dict.get('idiomas_disponibles') or game_dict.get('idiomas') or []
    image = game_dict.get('imagen_principal_url') or (game_dict.get('media_urls') and game_dict.get('media_urls')[0]) or ''
    rating = game_dict.get('puntuacion_promedio') or game_dict.get('puntacion_promedio') or None
    description = game_dict.get('descripcion_corta') or game_dict.get('descripcion') or ''

    # price: buscar en price_map por _id o id
    price = None
    if price_map:
        key_by__id = str(game_dict.get('_id')) if game_dict.get('_id') is not None else None
        key_by_id = str(game_dict.get('id')) if game_dict.get('id') is not None else None
        if key_by__id and key_by__id in price_map:
            price = price_map.get(key_by__id)
        elif key_by_id and key_by_id in price_map:
            price = price_map.get(key_by_id)

    return {
        'id': id_val,
        'title': title,
        'genres': genres,
        'platforms': platforms,
        'languages': languages,
        'image': image,
        'price': price,
        'rating': rating,
        'description': description,
    }


def map_game_detail(game_dict: dict) -> dict:
    """Mapea un documento de `games` a la estructura GameDetail esperada por el frontend.

    Estructura objetivo (resumen):
      id, title, developer, description, shortDescription, mainImage,
      averageRating, totalRatings, savedByUsers, estimatedHours, genres,
      platforms, onlineMultiplayer, localMultiplayer, requiresInternet,
      releaseDate, prices[], reviews[]
    """
    # Campos básicos
    gid = None
    try:
        raw_id = game_dict.get('id') if game_dict.get('id') is not None else game_dict.get('_id')
        if raw_id is not None:
            try:
                gid = int(raw_id)
            except Exception:
                gid = raw_id
    except Exception:
        gid = game_dict.get('_id')

    title = game_dict.get('nombre') or game_dict.get('title') or ''
    developer = game_dict.get('desarrollador') or game_dict.get('developer') or ''
    description = game_dict.get('descripcion') or game_dict.get('descripcion_corta') or ''
    shortDescription = game_dict.get('descripcion_corta') or ''
    mainImage = game_dict.get('imagen_principal_url') or (game_dict.get('media_urls') and game_dict.get('media_urls')[0]) or ''
    averageRating = game_dict.get('puntuacion_promedio') or game_dict.get('puntacion_promedio') or 0
    totalRatings = game_dict.get('reseñas_count') or game_dict.get('resenas_count') or 0
    savedByUsers = game_dict.get('veces_guardado') or 0
    estimatedHours = game_dict.get('duracion_estimada_horas') or game_dict.get('duracion_estimada') or 0
    genres = game_dict.get('generos') or []
    platforms = game_dict.get('plataformas_compatibles') or game_dict.get('plataformas') or []
    onlineMultiplayer = bool(game_dict.get('online_multiplayer'))
    localMultiplayer = bool(game_dict.get('local_multiplayer'))
    requiresInternet = bool(game_dict.get('requiere_internet'))
    releaseDate = game_dict.get('fecha_lanzamiento') or game_dict.get('release_date') or ''

    # prices and reviews placeholders - will be rellenados por el endpoint
    prices = []
    reviews = []

    return {
        'id': gid,
        'title': title,
        'developer': developer,
        'description': description,
        'shortDescription': shortDescription,
        'mainImage': mainImage,
        'averageRating': averageRating,
        'totalRatings': totalRatings,
        'savedByUsers': savedByUsers,
        'estimatedHours': estimatedHours,
        'genres': genres,
        'platforms': platforms,
        'onlineMultiplayer': onlineMultiplayer,
        'localMultiplayer': localMultiplayer,
        'requiresInternet': requiresInternet,
        'releaseDate': releaseDate,
        'prices': prices,
        'reviews': reviews,
    }




# ==================== ENDPOINTS: GAMES ====================

@app.get("/games", tags=["Games"])
async def get_games():
    """
    Obtener todos los documentos de la colección 'games'
    
    Returns:
        List[dict]: Lista de todos los juegos
    """
    try:
        docs = db.collection('games').stream()
        games = [doc_to_dict(doc) for doc in docs]
        return {
            "success": True,
            "count": len(games),
            "data": games
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener games: {str(e)}")


@app.get("/games/{game_id}", tags=["Games"])
async def get_game(game_id: str):
    """
    Obtener un documento específico de la colección 'games' por ID
    
    Args:
        game_id: ID del documento en Firestore
    
    Returns:
        dict: Datos del juego
    """
    try:
        doc = db.collection('games').document(game_id).get()
        
        if not doc.exists:
            raise HTTPException(
                status_code=404,
                detail=f"Juego con ID '{game_id}' no encontrado"
            )
        
        return {
            "success": True,
            "data": doc_to_dict(doc)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener game: {str(e)}")


# ==================== ENDPOINTS: GAMES (FORMATO FRONTEND) ====================

@app.get("/frontend/games", tags=["Games"])
async def get_games_frontend():
    """
    Obtener todos los documentos de la colección 'games' y devolverlos
    en la forma que espera el frontend (mapeo de campos).
    """
    try:
        docs = db.collection('games').stream()
        games = []
        for doc in docs:
            try:
                games.append(doc_to_dict(doc))
            except Exception as e:
                print(f"Error al convertir documento de games: {e}")
        print(f"Total juegos obtenidos: {len(games)}")

        # Cargar todos los precios y construir un mapa id_juego -> precio (primer tienda)
        price_map = {}
        try:
            prices_docs = db.collection('prices').stream()
            for pdoc in prices_docs:
                try:
                    pd = pdoc.to_dict() or {}
                    id_juego = pd.get('id_juego')
                    tiendas = pd.get('tiendas') or []
                    precio_val = None
                    if isinstance(tiendas, list) and len(tiendas) > 0:
                        first = tiendas[0]
                        if isinstance(first, dict):
                            precio_val = first.get('precio')
                    if id_juego is not None:
                        price_map[str(id_juego)] = precio_val
                except Exception as e:
                    print(f"Error al procesar documento de prices: {e}")
        except Exception as e:
            print(f"Error al obtener precios: {e}")
            price_map = {}

        mapped = []
        for g in games:
            try:
                mapped.append(map_game_to_frontend(g, price_map))
            except Exception as e:
                print(f"Error al mapear juego: {g.get('_id','?')}, error: {e}")

        print(f"Total juegos mapeados: {len(mapped)}")
        return {
            "success": True,
            "count": len(mapped),
            "data": mapped
        }
    except Exception as e:
        import traceback
        print("Error global en /frontend/games:", traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Error al obtener games (frontend): {str(e)}")


@app.get("/frontend/games/{game_id}", tags=["Games"])
async def get_game_frontend(game_id: str):
    """
    Obtener un documento específico de 'games' y devolverlo mapeado para el frontend.
    """
    try:
        doc = db.collection('games').document(game_id).get()
        if not doc.exists:
            raise HTTPException(
                status_code=404,
                detail=f"Juego con ID '{game_id}' no encontrado"
            )
        g = doc_to_dict(doc)

        # Buscar precio asociado (intentar varios keys)
        price_val = None
        try:
            # Intentar buscar por id_juego == game_id
            q = db.collection('prices').where('id_juego', '==', str(game_id)).limit(1).stream()
            found = None
            for pd in q:
                found = pd.to_dict() or {}
                break
            # Si no se encontró, intentar con el campo 'id' del juego
            if not found:
                gid = g.get('id')
                if gid is not None:
                    q2 = db.collection('prices').where('id_juego', '==', str(gid)).limit(1).stream()
                    for pd in q2:
                        found = pd.to_dict() or {}
                        break
            if found:
                tiendas = found.get('tiendas') or []
                if isinstance(tiendas, list) and len(tiendas) > 0:
                    first = tiendas[0]
                    if isinstance(first, dict):
                        price_val = first.get('precio')
        except Exception:
            price_val = None

        mapped = map_game_to_frontend(g, {str(game_id): price_val, str(g.get('id')): price_val})
        return {"success": True, "data": mapped}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener game (frontend): {str(e)}")


@app.get("/frontend/games/{game_id}/detail", tags=["Games"])
async def get_game_detail(game_id: str):
    """
    Obtener un GameDetail completo para el frontend, con precios y reseñas.
    """
    try:
        doc = db.collection('games').document(game_id).get()
        if not doc.exists:
            raise HTTPException(status_code=404, detail=f"Juego con ID '{game_id}' no encontrado")

        g = doc_to_dict(doc)
        detail = map_game_detail(g)

        # ---------- Prices: buscar documentos en 'prices' relacionados ----------
        prices_list = []
        try:
            # Intentar por id_juego igual a _id o id
            queries = []
            queries.append(db.collection('prices').where('id_juego', '==', str(game_id)).stream())
            if g.get('id') is not None:
                queries.append(db.collection('prices').where('id_juego', '==', str(g.get('id'))).stream())

            found_price_docs = []
            for q in queries:
                for pd in q:
                    found_price_docs.append(pd.to_dict() or {})

            # Construir lista de StorePrice a partir de todos los documentos encontrados
            for pd in found_price_docs:
                tiendas = pd.get('tiendas') or []
                for idx, tienda in enumerate(tiendas):
                    if not isinstance(tienda, dict):
                        continue
                    store_name = tienda.get('nombre_tienda') or tienda.get('nombre_tienda ') or tienda.get('nombre') or tienda.get('storeName') or ''
                    price_val = tienda.get('precio') or tienda.get('price') or 0
                    url = tienda.get('url_tienda') or tienda.get('url') or ''
                    prices_list.append({
                        'id': idx,
                        'storeName': store_name,
                        'price': price_val,
                        'url': url,
                    })
        except Exception:
            prices_list = []

        # ---------- Reviews: intentar leer colecciones comunes de reseñas ----------
        reviews_list = []
        try:
            # Buscamos en varias colecciones posibles
            possible_collections = ['reviews', 'reseñas', 'resenas', 'game_reviews']
            found = []
            for col in possible_collections:
                coll = db.collection(col)
                if coll:
                    # varios campos donde la reseña puede apuntar al juego
                    for field in ('game_id', 'id_juego', 'gameId', 'game'):
                        try:
                            q = coll.where(field, '==', str(game_id)).stream()
                            for rdoc in q:
                                found.append(rdoc.to_dict() or {})
                        except Exception:
                            continue
            # Mapear reseñas encontradas
            for idx, r in enumerate(found):
                rid = None
                try:
                    raw_rid = r.get('id')
                    if raw_rid is not None:
                        try:
                            rid = int(raw_rid)
                        except Exception:
                            rid = idx
                    else:
                        rid = idx
                except Exception:
                    rid = idx

                userName = r.get('userName') or r.get('user') or r.get('usuario') or ''
                rating = r.get('rating') or r.get('puntaje') or r.get('puntuacion') or 0
                comment = r.get('comment') or r.get('comentario') or r.get('texto') or ''
                date = r.get('date') or r.get('fecha') or ''
                reviews_list.append({
                    'id': rid,
                    'userName': userName,
                    'rating': rating,
                    'comment': comment,
                    'date': str(date),
                })
        except Exception:
            reviews_list = []

        detail['prices'] = prices_list
        detail['reviews'] = reviews_list

        return {"success": True, "data": detail}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener game detail: {str(e)}")


@app.get("/frontend/games/minimal", tags=["Games"])
async def get_games_minimal():
    """
    Devuelve una lista de juegos con campos mínimos para el frontend:
    Game { id, title, image }
    """
    try:
        docs = db.collection('games').stream()
        results = []
        for doc in docs:
            g = doc_to_dict(doc) or {}
            gid = None
            try:
                raw_id = g.get('id') if g.get('id') is not None else g.get('_id')
                gid = int(raw_id) if raw_id is not None else None
            except Exception:
                gid = g.get('_id')

            results.append({
                'id': gid,
                'title': g.get('nombre') or g.get('title') or '',
                'image': g.get('imagen_principal_url') or (g.get('media_urls') and g.get('media_urls')[0]) or '',
            })

        return {"success": True, "count": len(results), "data": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener games minimal: {str(e)}")


@app.get("/frontend/game-lists", tags=["Games"])
async def get_game_lists():
    """
    Devuelve listas de juegos (GameList) con campos:
    { id, name, isDefault, gameIds }

    Esta implementación busca una colección `game_lists` en Firestore. Si no existe,
    devolverá una lista vacía.
    """
    try:
        results = []
        try:
            docs = db.collection('game_lists').stream()
            for doc in docs:
                ld = doc.to_dict() or {}
                results.append({
                    'id': doc.id,
                    'name': ld.get('name') or ld.get('nombre') or '',
                    'isDefault': bool(ld.get('isDefault') or ld.get('default') or False),
                    'gameIds': [int(x) if isinstance(x, (int, float, str)) and str(x).isdigit() else x for x in (ld.get('gameIds') or ld.get('games') or [])]
                })
        except Exception:
            results = []

        return {"success": True, "count": len(results), "data": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener game lists: {str(e)}")




# ==================== ENDPOINTS: PRICES ====================

@app.get("/prices", tags=["Prices"])
async def get_prices():
    """
    Obtener todos los documentos de la colección 'prices'
    
    Returns:
        List[dict]: Lista de todos los precios
    """
    try:
        docs = db.collection('prices').stream()
        prices = [doc_to_dict(doc) for doc in docs]
        return {
            "success": True,
            "count": len(prices),
            "data": prices
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener prices: {str(e)}")


@app.get("/prices/{price_id}", tags=["Prices"])
async def get_price(price_id: str):
    """
    Obtener un documento específico de la colección 'prices' por ID
    
    Args:
        price_id: ID del documento en Firestore
    
    Returns:
        dict: Datos del precio
    """
    try:
        doc = db.collection('prices').document(price_id).get()
        
        if not doc.exists:
            raise HTTPException(
                status_code=404,
                detail=f"Precio con ID '{price_id}' no encontrado"
            )
        
        return {
            "success": True,
            "data": doc_to_dict(doc)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener price: {str(e)}")


# ==================== ENDPOINTS: USUARIOS ====================

@app.get("/usuarios", tags=["Usuarios"])
async def get_usuarios():
    """
    Obtener todos los documentos de la colección 'usuarios'
    
    Returns:
        List[dict]: Lista de todos los usuarios
    """
    try:
        docs = db.collection('usuarios').stream()
        usuarios = [doc_to_dict(doc) for doc in docs]
        return {
            "success": True,
            "count": len(usuarios),
            "data": usuarios
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener usuarios: {str(e)}")


@app.get("/usuarios/{usuario_id}", tags=["Usuarios"])
async def get_usuario(usuario_id: str):
    """
    Obtener un documento específico de la colección 'usuarios' por ID
    
    Args:
        usuario_id: ID del documento en Firestore
    
    Returns:
        dict: Datos del usuario
    """
    try:
        doc = db.collection('usuarios').document(usuario_id).get()
        
        if not doc.exists:
            raise HTTPException(
                status_code=404,
                detail=f"Usuario con ID '{usuario_id}' no encontrado"
            )
        
        return {
            "success": True,
            "data": doc_to_dict(doc)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener usuario: {str(e)}")


# ==================== ENDPOINT: HEALTH CHECK ====================

@app.get("/health", tags=["Health"])
async def health_check():
    """
    Verificar el estado de la API
    
    Returns:
        dict: Estado de la API y conexión a Firestore
    """
    try:
        # Verificar conexión a Firestore intentando una lectura simple
        db.collection('games').limit(1).stream()
        
        return {
            "status": "healthy",
            "message": "API y conexión a Firestore funcionando correctamente"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"Error de conexión a Firestore: {str(e)}"
        }


# ==================== ENDPOINT: ROOT ====================

@app.get("/", tags=["Info"])
async def root():
    """
    Información sobre la API
    """
    return {
        "name": "CrossGame API",
        "version": "1.0.0",
        "description": "API FastAPI para acceder a datos de CrossGame desde Firestore",
        "documentation": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    
    # Obtener configuración del servidor desde variables de entorno
    host = os.getenv('API_HOST', '0.0.0.0')
    port = int(os.getenv('API_PORT', '8000'))
    reload = os.getenv('API_RELOAD', 'true').lower() == 'true'
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload
    )
