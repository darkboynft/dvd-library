import os
import json
import urllib.request
import urllib.parse
import time
import sys

# Reconfigurar la salida estándar para usar UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU"
WORKSPACE_DIR = r"c:\Users\G713\Downloads\VHS\vhs-library-main"
MOVIES_JS_PATH = os.path.join(WORKSPACE_DIR, "assets", "movies.js")

def query_tmdb_details(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?append_to_response=credits&language=es-ES"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {TMDB_TOKEN}",
        "Accept": "application/json"
    })
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        print(f"Error cargando ID {movie_id}: {e}")
        return None

def main():
    print("Leyendo movies.js...")
    if not os.path.exists(MOVIES_JS_PATH):
        print("No se encontró movies.js")
        return
        
    with open(MOVIES_JS_PATH, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Extraer el JSON
    start_idx = content.find('[')
    end_idx = content.rfind(']') + 1
    
    if start_idx == -1 or end_idx == 0:
        print("Formato inválido de movies.js")
        return
        
    json_str = content[start_idx:end_idx]
    movies = json.loads(json_str)
    
    total = len(movies)
    print(f"Total películas encontradas: {total}")
    
    enriched_count = 0
    start_time = time.time()
    
    for idx, m in enumerate(movies):
        tmdb_id = m.get('tmdbId')
        
        # Si ya tiene productora, nos lo saltamos (a menos que queramos sobreescribir)
        if 'productora' in m and m.get('productora') != "Desconocida":
            continue
            
        if not tmdb_id:
            m['productora'] = "Desconocida"
            m['runtime'] = "Desconocida"
            m['rating'] = "Desconocida"
            m['genres'] = [m.get('category', "Desconocido")]
            m['backdrop'] = ""
            continue
            
        print(f"[{idx+1}/{total}] Enriqueciendo '{m['title']}' (ID: {tmdb_id})...")
        details = query_tmdb_details(tmdb_id)
        
        if details:
            # Productoras
            companies = details.get('production_companies', [])
            productora = " / ".join([c['name'] for c in companies[:3]]) if companies else "Desconocida"
            m['productora'] = productora
            
            # Duración
            runtime = details.get('runtime')
            m['runtime'] = f"{runtime} min" if runtime else "Desconocida"
            
            # Calificación
            vote_average = details.get('vote_average')
            m['rating'] = f"{vote_average:.1f}/10" if vote_average else "Desconocida"
            
            # Géneros (3 categorías)
            genres = [g['name'] for g in details.get('genres', [])]
            m['genres'] = genres[:3] if genres else [m.get('category', "Desconocido")]
            
            # Backdrop
            backdrop_path = details.get('backdrop_path')
            m['backdrop'] = f"https://image.tmdb.org/t/p/w780{backdrop_path}" if backdrop_path else ""
            
            enriched_count += 1
            time.sleep(0.05) # Pequeño delay
        else:
            m['productora'] = "Desconocida"
            m['runtime'] = "Desconocida"
            m['rating'] = "Desconocida"
            m['genres'] = [m.get('category', "Desconocido")]
            m['backdrop'] = ""
            
        # Guardar cada 50 películas por seguridad
        if enriched_count % 50 == 0 and enriched_count > 0:
            print("Guardando progreso parcial...")
            save_movies(movies)
            
    print("Guardando resultado final...")
    save_movies(movies)
    print(f"¡Terminado! Se enriquecieron {enriched_count} películas en {time.time() - start_time:.1f} segundos.")

def save_movies(movies):
    js_content = f"// Base de datos de DVDs generada automáticamente\nwindow.movieData = {json.dumps(movies, indent=4, ensure_ascii=False)};\n"
    with open(MOVIES_JS_PATH, 'w', encoding='utf-8') as f:
        f.write(js_content)

if __name__ == '__main__':
    main()
