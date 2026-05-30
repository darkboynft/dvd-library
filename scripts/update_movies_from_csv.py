import csv
import json
import os
import urllib.request
import urllib.parse
import sys
from pathlib import Path

# TMDB token defined in enrich_metadata.py (copy here for convenience)
TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU"

WORKSPACE_DIR = r"c:\\Users\\G713\\Downloads\\VHS\\vhs-library-main"
CSV_PATH = os.path.join(WORKSPACE_DIR, "lista-arreglar.csv")
MOVIES_JS_PATH = os.path.join(WORKSPACE_DIR, "assets", "movies.js")

def fetch_tmdb_details(tmdb_id):
    url = f"https://api.themoviedb.org/3/movie/{tmdb_id}?append_to_response=credits&language=es-ES"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {TMDB_TOKEN}",
        "Accept": "application/json"
    })
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        print(f"Error fetching TMDB ID {tmdb_id}: {e}")
        return None

def search_tmdb_by_title(title):
    query = urllib.parse.quote(title)
    url = f"https://api.themoviedb.org/3/search/movie?query={query}&language=es-ES"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {TMDB_TOKEN}",
        "Accept": "application/json"
    })
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            if data.get('results'):
                return data['results'][0]
    except Exception as e:
        print(f"Error searching TMDB for title {title}: {e}")
    return None

def extract_director(credits):
    if not credits:
        return "Desconocido"
    for crew in credits.get('crew', []):
        if crew.get('job') == 'Director':
            return crew.get('name', 'Desconocido')
    return "Desconocido"

def extract_cast(credits, limit=5):
    if not credits:
        return []
    cast_list = []
    for c in credits.get('cast', [])[:limit]:
        name = c.get('name')
        if name:
            cast_list.append(name)
    return cast_list


def build_movie_object(csv_row, tmdb_data):
    # Base fields from TMDB
    title = tmdb_data.get('title', csv_row.get('Título en DVD Library (Asignado)', 'Desconocido'))
    original_title = tmdb_data.get('original_title', title)
    release_date = tmdb_data.get('release_date', '')
    year = int(release_date[:4]) if release_date else 0
    overview = tmdb_data.get('overview', '')
    poster_path = tmdb_data.get('poster_path')
    poster = f"./posters/{poster_path.split('/')[-1]}.webp" if poster_path else './no-poster.png'
    # Director and cast from credits
    credits = tmdb_data.get('credits', {})
    director = extract_director(credits)
    cast = extract_cast(credits)
    # Genres
    genres = [g.get('name') for g in tmdb_data.get('genres', [])][:3]
    # Runtime and rating
    runtime_val = tmdb_data.get('runtime')
    runtime = f"{runtime_val} min" if runtime_val else "Desconocida"
    vote_average = tmdb_data.get('vote_average')
    rating = f"{vote_average:.1f}/10" if isinstance(vote_average, (int, float)) else "Desconocida"
    # Backdrop
    backdrop_path = tmdb_data.get('backdrop_path')
    backdrop = f"https://image.tmdb.org/t/p/w780{backdrop_path}" if backdrop_path else ""
    # Preserve category info from CSV
    category = csv_row.get('Categoría / Subcategoría', 'Acción')
    subcategory = csv_row.get('Categoría / Subcategoría', 'Acción')
    # Folder path – keep as empty or derive from original filename without extension
    original_file = csv_row.get('Referencia de Archivo (Original)', '')
    folder_path = os.path.splitext(original_file)[0] if original_file else ''
    # Build dict matching movies.js structure
    return {
        "title": title,
        "originalTitle": original_title,
        "category": category,
        "subCategory": subcategory,
        "director": director,
        "year": year,
        "cast": cast,
        "overview": overview,
        "poster": poster,
        "folderPath": folder_path,
        "tmdbId": int(csv_row.get('ID TMDB REFERNCIA CORRECTA', 0) or 0),
                "productora": " / ".join([c.get('name') for c in tmdb_data.get('production_companies', [])[:3]]) or "Desconocida",
        "runtime": runtime,
        "rating": rating,
        "genres": genres or [category],
        "backdrop": backdrop
    }

def main():
    # Load CSV
    with open(CSV_PATH, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        rows = [row for row in reader]

    # Load existing movies.js JSON block
    with open(MOVIES_JS_PATH, 'r', encoding='utf-8') as f:
        content = f.read()
    start_idx = content.find('[')
    end_idx = content.rfind(']') + 1
    json_str = content[start_idx:end_idx]
    movies = json.loads(json_str)

    # Build lookup dictionaries
    movies_by_title = {m.get('title'): m for m in movies}
    # Use folderPath (derived from original filename) as secondary key
    movies_by_folder = {m.get('folderPath'): m for m in movies if m.get('folderPath')}

    updated = False
    for row in rows:
        current_title = row.get('Título en DVD Library (Asignado)')
        correct_id = row.get('ID TMDB REFERNCIA CORRECTA')
        if not correct_id or correct_id.strip() == '' or correct_id.strip().lower() == 'none':
            continue
        # Fetch TMDB details
        tmdb_data = fetch_tmdb_details(correct_id)
        if not tmdb_data:
            continue
        # Build new movie object
        new_movie = build_movie_object(row, tmdb_data)
        # Determine which movie this row refers to (by original filename or current title)
        original_file = row.get('Referencia de Archivo (Original)', '')
        base_name = os.path.splitext(original_file)[0] if original_file else ''
        target_movie = None
        if base_name and base_name in movies_by_folder:
            target_movie = movies_by_folder[base_name]
        else:
            # fallback to title match
            target_movie = movies_by_title.get(current_title)
        if not target_movie:
            # No existing movie matched; create a new entry
            movies.append(new_movie)
            updated = True
            continue
        for i, m in enumerate(movies):
            if m is target_movie:
                movies[i] = new_movie
                updated = True
                break

    if not updated:
        print("No movies were updated.")
        return

    # Download missing posters (those still using placeholder)
    posters_dir = Path(WORKSPACE_DIR) / "assets" / "posters"
    posters_dir.mkdir(parents=True, exist_ok=True)

    # First attempt using existing tmdbId
    for m in movies:
        if m.get('poster') == './no-poster.png' and m.get('tmdbId'):
            tmdb_id = m['tmdbId']
            tmdb_data = fetch_tmdb_details(str(tmdb_id))
            if tmdb_data and tmdb_data.get('poster_path'):
                poster_url = f"https://image.tmdb.org/t/p/w500{tmdb_data['poster_path']}"
                local_filename = posters_dir / f"{tmdb_id}.jpg"
                if not local_filename.is_file():
                    try:
                        urllib.request.urlretrieve(poster_url, str(local_filename))
                    except Exception as e:
                        print(f"Error downloading poster for TMDB ID {tmdb_id}: {e}")
                m['poster'] = f"./posters/{local_filename.name}"
                continue

    # Fallback: search by title
    for m in movies:
        if m.get('poster') == './no-poster.png':
            title = m.get('title')
            if not title:
                continue
            search_res = search_tmdb_by_title(title)
            if search_res and search_res.get('poster_path'):
                tmdb_id = search_res.get('id')
                poster_url = f"https://image.tmdb.org/t/p/w500{search_res['poster_path']}"
                local_filename = posters_dir / f"{tmdb_id}.jpg"
                if not local_filename.is_file():
                    try:
                        urllib.request.urlretrieve(poster_url, str(local_filename))
                    except Exception as e:
                        print(f"Error downloading poster for TMDB ID {tmdb_id}: {e}")
                m['poster'] = f"./posters/{local_filename.name}"
                m['tmdbId'] = tmdb_id

    # Re‑write movies.js with updated poster paths
    new_json = json.dumps(movies, indent=4, ensure_ascii=False)
    new_content = f"// Base de datos de DVDs generada automáticamente\nwindow.movieData = {new_json};\n"
    with open(MOVIES_JS_PATH, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f"movies.js has been updated (including missing posters) with {len(movies)} entries.")

if __name__ == '__main__':
    main()
