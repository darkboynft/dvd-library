import os, json, re, requests, pathlib, sys

# Paths (adjust if repository root changes)
BASE_DIR = pathlib.Path(__file__).resolve().parents[1]
ASSETS_DIR = BASE_DIR / 'assets'
POSTERS_DIR = ASSETS_DIR / 'posters'
POSTERS_DIR.mkdir(parents=True, exist_ok=True)

MOVIES_JS = BASE_DIR / 'assets' / 'movies.js'

# TMDB API token (replace with your actual token if needed)
TMDB_TOKEN = os.getenv('TMDB_API_TOKEN') or "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU"
HEADERS = {"Authorization": f"Bearer {TMDB_TOKEN}"}

# Helper to fetch movie details by TMDB ID
def fetch_by_id(tmdb_id):
    url = f"https://api.themoviedb.org/3/movie/{tmdb_id}"
    resp = requests.get(url, headers=HEADERS, timeout=10)
    if resp.status_code == 200:
        return resp.json()
    return None

# Helper to search by title
def clean_title(title):
    """Return a simplified title for TMDB search.
    Removes year, special characters, and extra whitespace.
    """
    import re
    # Remove content within parentheses and brackets
    title = re.sub(r"[\(\[\{].*?[\)\]\}]", "", title)
    # Remove digits and common sequel indicators (e.g., 4.0, II, III)
    title = re.sub(r"\b\d+(?:\.\d+)?\b", "", title)
    # Remove extra whitespace and trim
    title = " ".join(title.split())
    return title

def search_movie(title, year=None):
    """Search TMDB for a movie using multiple strategies.
    Tries original title, cleaned title, short title, and varies language.
    If a release year is provided, it is used to narrow results.
    Returns the first matching result dict or None.
    """
    url = "https://api.themoviedb.org/3/search/movie"
    # Prepare title variations
    variations = [title]
    cleaned = clean_title(title)
    if cleaned and cleaned != title:
        variations.append(cleaned)
    words = title.split()
    if len(words) > 2:
        variations.append(" ".join(words[:2]))
    languages = ["es-ES", "en-US"]
    for lang in languages:
        for q in variations:
            params = {"query": q, "include_adult": "false", "language": lang}
            if year:
                params["primary_release_year"] = year
            resp = requests.get(url, headers=HEADERS, params=params, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                if data.get('results'):
                    return data['results'][0]
    return None

def load_movies():
    """Load movies array from movies.js, handling backslashes safely.
    The raw JavaScript array may contain unescaped backslashes which JSON cannot parse.
    We double‑escape them before feeding to json.loads.
    """
    text = MOVIES_JS.read_text(encoding='utf-8')
    match = re.search(r'window\.movieData\s*=\s*(\[.*?\])\s*;', text, re.DOTALL)
    if not match:
        print('Unable to parse movies.js')
        sys.exit(1)
    raw_array = match.group(1)
    # Escape stray backslashes that are not part of valid JSON escapes
    # Valid escapes: \", \\/, \\b, \\f, \\n, \\r, \\t, \\uXXXX
    safe_array = re.sub(r'\\(?!(?:["\\/bfnrt]|u))', r'\\\\', raw_array)
    movies = json.loads(safe_array, strict=False)
    # Return movies and original text for later replacement
    return movies, text, match.start(1), match.end(1)


movies, raw_text, start, end = load_movies()
missing = [m for m in movies if m.get('poster') == './no-poster.png']
print(f'Found {len(missing)} movies with missing posters')

updated = 0
for movie in missing:
    tmdb_id = movie.get('tmdbId')
    details = None
    title = movie.get('title', '')
    # Extract year if release_date present
    year = None
    if movie.get('release_date'):
        try:
            year = int(movie['release_date'][:4])
        except Exception:
            pass
    if title:
        details = search_movie(title, year)
    # If not found, try cleaned title via search_movie (function already handles cleaning)
    if not details:
        details = search_movie(clean_title(title), year)
    # If still not found, try originalTitle if exists
    if not details and movie.get('originalTitle'):
        details = search_movie(movie['originalTitle'])
    # If still not found, try just first two words of title as a last resort
    if not details:
        words = title.split()
        if len(words) > 2:
            short_title = " ".join(words[:2])
            details = search_movie(short_title)
    if details:
        tmdb_id = details.get('id')
        movie['tmdbId'] = tmdb_id
    if not details:
        print(f"Could not find TMDB data for '{movie.get('title')}'")
        continue
    poster_path = details.get('poster_path')
    if not poster_path:
        print(f"No poster path for '{movie.get('title')}'")
        continue
    # Download poster
    img_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
    img_resp = requests.get(img_url, timeout=10)
    if img_resp.status_code != 200:
        print(f"Failed to download poster for '{movie.get('title')}'")
        continue
    ext = os.path.splitext(poster_path)[1] or '.jpg'
    poster_file = POSTERS_DIR / f"{tmdb_id}{ext}"
    poster_file.write_bytes(img_resp.content)
    # Update movie entry path (relative to assets folder)
    relative_path = f"./posters/{poster_file.name}"
    movie['poster'] = relative_path
    # Optionally update other fields
    movie['overview'] = details.get('overview') or movie.get('overview')
    movie['release_date'] = details.get('release_date') or movie.get('release_date')
    updated += 1
    print(f"Updated poster for '{movie.get('title')}'")

# Write back movies.js
new_array_str = json.dumps(movies, ensure_ascii=False, indent=2)
new_content = re.sub(r'window\.movieData\s*=\s*\[.*?\]\s*;', f"window.movieData = {new_array_str};", raw_text, flags=re.DOTALL)
MOVIES_JS.write_text(new_content, encoding='utf-8')
print(f'Finished. Updated {updated} posters.')
