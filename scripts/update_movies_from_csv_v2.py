import csv
import json
import os
import urllib.request
import urllib.parse
import sys
import re
import unicodedata
from pathlib import Path

# Reconfigure stdout to use UTF-8 on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# TMDB token
TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU"

WORKSPACE_DIR = r"c:\Users\G713\Downloads\VHS\vhs-library-main"
CSV_PATH = os.path.join(WORKSPACE_DIR, "lista-arreglar.csv")
MOVIES_JS_PATH = os.path.join(WORKSPACE_DIR, "assets", "movies.js")

def clean_text(text):
    if not text:
        return ""
    # Remove warning emoji and text
    text = re.sub(r"⚠️\s*Revisar", "", text, flags=re.IGNORECASE)
    # Remove accents/diacritics
    text = "".join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')
    # Lowercase and remove non-alphanumeric chars
    text = text.lower()
    text = re.sub(r"[^a-z0-9]", "", text)
    return text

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

def main():
    print("Loading CSV...")
    if not os.path.exists(CSV_PATH):
        print(f"CSV not found at {CSV_PATH}")
        return
        
    with open(CSV_PATH, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        rows = [row for row in reader]

    print("Loading movies.js via Node.js...")
    import subprocess
    node_cmd = [
        "node",
        "-e",
        "const fs = require('fs'); const content = fs.readFileSync('assets/movies.js', 'utf8'); const sandbox = { window: {} }; require('vm').runInNewContext(content, sandbox); console.log(JSON.stringify(sandbox.window.movieData));"
    ]
    try:
        result = subprocess.run(node_cmd, capture_output=True, check=True, cwd=WORKSPACE_DIR)
        movies = json.loads(result.stdout.decode('utf-8'))
    except Exception as e:
        print(f"Error loading movies.js via Node: {e}")
        return
    
    print(f"Loaded {len(movies)} movies.")
    
    # Deduplicate original list based on (title, folderPath) to remove previous run duplicates
    seen = set()
    deduped_movies = []
    for m in movies:
        key = (m.get('title'), m.get('folderPath'))
        if key not in seen:
            seen.add(key)
            deduped_movies.append(m)
    
    print(f"Deduplicated to {len(deduped_movies)} movies.")
    movies = deduped_movies

    posters_dir = Path(WORKSPACE_DIR) / "posters"
    posters_dir.mkdir(parents=True, exist_ok=True)

    updated_count = 0
    
    for row in rows:
        old_title = row.get('Título en DVD Library (Asignado)', '').strip()
        old_id_str = row.get('ID TMDB REFERNCIA ANTIGUA', '').strip()
        correct_id_str = row.get('ID TMDB REFERNCIA CORRECTA', '').strip()
        original_file = row.get('Referencia de Archivo (Original)', '').strip()
        
        if not correct_id_str or correct_id_str.lower() in ('', 'none', 'null'):
            continue
            
        print(f"\nProcessing CSV row: {old_title} -> Correct TMDB: {correct_id_str}")
        
        # Match target movie in movies list
        target_movie = None
        
        # Matcher 1: By Old TMDB ID
        if old_id_str and old_id_str.isdigit():
            old_id = int(old_id_str)
            for m in movies:
                if m.get('tmdbId') == old_id:
                    target_movie = m
                    print(f"  Matched by TMDB ID: {old_id}")
                    break
                    
        # Matcher 2: By Cleaned Title
        if not target_movie and old_title:
            cleaned_old_title = clean_text(old_title)
            for m in movies:
                if clean_text(m.get('title')) == cleaned_old_title:
                    target_movie = m
                    print(f"  Matched by Title: '{m.get('title')}'")
                    break
                    
        # Matcher 3: By Original File Name / folderPath
        if not target_movie and original_file:
            base_name = os.path.splitext(original_file)[0]
            cleaned_base = clean_text(base_name)
            for m in movies:
                if clean_text(m.get('folderPath')) == cleaned_base or clean_text(m.get('title')) == cleaned_base:
                    target_movie = m
                    print(f"  Matched by original file/folder: '{m.get('title')}'")
                    break
                    
        if not target_movie:
            print(f"  ⚠️ Could not find target movie in movies.js for '{old_title}' / File: '{original_file}'")
            continue
            
        # Fetch correct details from TMDB
        tmdb_data = fetch_tmdb_details(correct_id_str)
        if not tmdb_data:
            print(f"  ❌ Failed to fetch TMDB details for ID {correct_id_str}")
            continue
            
        # Extract correct fields
        correct_title = tmdb_data.get('title', target_movie.get('title'))
        original_title = tmdb_data.get('original_title', correct_title)
        release_date = tmdb_data.get('release_date', '')
        year = int(release_date[:4]) if release_date else target_movie.get('year', 0)
        overview = tmdb_data.get('overview') or target_movie.get('overview', '')
        
        # Download and save correct poster
        poster_path = tmdb_data.get('poster_path')
        poster_file_url = f"./posters/{correct_id_str}.jpg"
        if poster_path:
            poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
            local_filename = posters_dir / f"{correct_id_str}.jpg"
            if not local_filename.is_file():
                try:
                    urllib.request.urlretrieve(poster_url, str(local_filename))
                    print(f"  Downloaded poster: {local_filename.name}")
                except Exception as e:
                    print(f"  ❌ Error downloading poster: {e}")
            poster_file_url = f"./posters/{local_filename.name}"
        else:
            poster_file_url = './no-poster.png'
            
        # Backdrop
        backdrop_path = tmdb_data.get('backdrop_path')
        backdrop = f"https://image.tmdb.org/t/p/w780{backdrop_path}" if backdrop_path else ""
        
        # Credits & Genres
        credits = tmdb_data.get('credits', {})
        director = extract_director(credits)
        cast = extract_cast(credits)
        genres = [g.get('name') for g in tmdb_data.get('genres', [])][:3]
        
        # Runtime and rating
        runtime_val = tmdb_data.get('runtime')
        runtime = f"{runtime_val} min" if runtime_val else "Desconocida"
        vote_average = tmdb_data.get('vote_average')
        rating = f"{vote_average:.1f}/10" if isinstance(vote_average, (int, float)) else "Desconocida"
        
        # Product Companies
        companies = tmdb_data.get('production_companies', [])
        productora = " / ".join([c.get('name') for c in companies[:3]]) if companies else "Desconocida"
        
        # Preserve original categories/subcategories if we want or use CSV's
        cat_sub = row.get('Categoría / Subcategoría', target_movie.get('category'))
        if '/' in cat_sub:
            category = cat_sub.split('/')[0].strip()
            subcategory = cat_sub.split('/')[1].strip()
        else:
            category = cat_sub
            subcategory = cat_sub
            
        folder_path = os.path.splitext(original_file)[0] if original_file else target_movie.get('folderPath', '')
        
        # Update movie in-place
        target_movie['title'] = correct_title
        target_movie['originalTitle'] = original_title
        target_movie['category'] = category
        target_movie['subCategory'] = subcategory
        target_movie['director'] = director
        target_movie['year'] = year
        target_movie['cast'] = cast
        target_movie['overview'] = overview
        target_movie['poster'] = poster_file_url
        target_movie['folderPath'] = folder_path
        target_movie['tmdbId'] = int(correct_id_str)
        target_movie['productora'] = productora
        target_movie['runtime'] = runtime
        target_movie['rating'] = rating
        target_movie['genres'] = genres or [category]
        target_movie['backdrop'] = backdrop
        
        updated_count += 1
        print(f"  ✅ Correctly updated movie: '{correct_title}' (TMDB ID: {correct_id_str})")

    # Re-write movies.js with updated database
    print(f"\nRe-writing movies.js with {len(movies)} entries...")
    new_json = json.dumps(movies, indent=4, ensure_ascii=False)
    new_content = f"// Base de datos de DVDs generada automáticamente\nwindow.movieData = {new_json};\n"
    with open(MOVIES_JS_PATH, 'w', encoding='utf-8') as f:
        f.write(new_content)
        
    print(f"Successfully finished updating. Updated {updated_count} movies.")

if __name__ == '__main__':
    main()
