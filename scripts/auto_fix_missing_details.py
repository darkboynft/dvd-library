import json
import subprocess
import os
import urllib.request
import urllib.parse
import sys
import time
from pathlib import Path

# TMDB token
TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU"

WORKSPACE_DIR = r"c:\Users\G713\Downloads\VHS\vhs-library-main"
MOVIES_JS_PATH = os.path.join(WORKSPACE_DIR, "assets", "movies.js")

# Reconfigure stdout to use UTF-8 on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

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
        print(f"Error searching TMDB for title '{title}': {e}")
    return None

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
        print(f"Error fetching details for TMDB ID {tmdb_id}: {e}")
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
    print("Loading movies.js via Node.js...")
    node_cmd = [
        "node",
        "-e",
        "const fs = require('fs'); const content = fs.readFileSync('assets/movies.js', 'utf8'); const sandbox = { window: {} }; require('vm').runInNewContext(content, sandbox); console.log(JSON.stringify(sandbox.window.movieData));"
    ]
    try:
        result = subprocess.run(node_cmd, capture_output=True, check=True, cwd=WORKSPACE_DIR)
        movies = json.loads(result.stdout.decode('utf-8'))
    except Exception as e:
        print(f"Error loading movies.js: {e}")
        return

    print(f"Loaded {len(movies)} movies.")
    
    posters_dir = Path(WORKSPACE_DIR) / "posters"
    posters_dir.mkdir(parents=True, exist_ok=True)
    
    updated_count = 0
    
    for m in movies:
        title = m.get('title')
        tmdb_id = m.get('tmdbId')
        poster = m.get('poster')
        
        # We process movies that have no poster, have "./no-poster.png", or have null/0 tmdbId
        needs_fix = False
        if not poster or poster == './no-poster.png':
            needs_fix = True
        elif not tmdb_id or tmdb_id in (0, "0", "null", None):
            needs_fix = True
            
        if not needs_fix:
            continue
            
        print(f"\nFixing missing details/poster for: '{title}' (Current TMDB ID: {tmdb_id})")
        
        correct_tmdb_id = tmdb_id
        
        # Hardcode manual corrections for Arack Attack and Ciguenias
        if title.lower() == "arack attack":
            correct_tmdb_id = 8869
        elif title.lower() == "ciguenias":
            correct_tmdb_id = 283115
            
        # If no valid TMDB ID, search by title on TMDB
        if not correct_tmdb_id or correct_tmdb_id in (0, "0", "null", None):
            search_res = search_tmdb_by_title(title)
            if search_res:
                correct_tmdb_id = search_res.get('id')
                print(f"  Found TMDB ID via search: {correct_tmdb_id}")
            else:
                # Try cleaning title a bit for search
                cleaned_title = title.replace(":", "").replace("-", "")
                search_res = search_tmdb_by_title(cleaned_title)
                if search_res:
                    correct_tmdb_id = search_res.get('id')
                    print(f"  Found TMDB ID via cleaned search: {correct_tmdb_id}")
                    
        if not correct_tmdb_id:
            print(f"  ❌ Could not find TMDB entry for '{title}'")
            continue
            
        # Fetch details
        tmdb_data = fetch_tmdb_details(correct_tmdb_id)
        if not tmdb_data:
            print(f"  ❌ Failed to fetch TMDB details for ID {correct_tmdb_id}")
            continue
            
        # Update details
        correct_title = tmdb_data.get('title', title)
        original_title = tmdb_data.get('original_title', correct_title)
        release_date = tmdb_data.get('release_date', '')
        year = int(release_date[:4]) if release_date else m.get('year', 2000)
        overview = tmdb_data.get('overview') or m.get('overview', '')
        
        # Poster
        poster_path = tmdb_data.get('poster_path')
        poster_file_url = f"./posters/{correct_tmdb_id}.jpg"
        if poster_path:
            poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
            local_filename = posters_dir / f"{correct_tmdb_id}.jpg"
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
        
        # Apply updates
        m['title'] = correct_title
        m['originalTitle'] = original_title
        m['director'] = director
        m['year'] = year
        m['cast'] = cast
        m['overview'] = overview
        m['poster'] = poster_file_url
        m['tmdbId'] = int(correct_tmdb_id)
        m['productora'] = productora
        m['runtime'] = runtime
        m['rating'] = rating
        m['genres'] = genres or [m.get('category')]
        m['backdrop'] = backdrop
        
        updated_count += 1
        print(f"  ✅ Successfully fixed movie: '{correct_title}' (TMDB ID: {correct_tmdb_id})")
        time.sleep(0.05)

    if updated_count > 0:
        print(f"\nRe-writing movies.js with {len(movies)} entries...")
        new_json = json.dumps(movies, indent=4, ensure_ascii=False)
        new_content = f"// Base de datos de DVDs generada automáticamente\nwindow.movieData = {new_json};\n"
        with open(MOVIES_JS_PATH, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Successfully finished fixing. Fixed {updated_count} movies.")
    else:
        print("\nNo movies needed fixing.")

if __name__ == '__main__':
    main()
