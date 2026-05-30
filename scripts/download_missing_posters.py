import os, re, csv, json, requests, pathlib, sys

BASE_DIR = pathlib.Path(__file__).resolve().parents[1]
ASSETS_DIR = BASE_DIR / 'assets'
POSTERS_DIR = ASSETS_DIR / 'posters'
POSTERS_DIR.mkdir(parents=True, exist_ok=True)

MOVIES_JS = BASE_DIR / 'assets' / 'movies.js'
CSV_PATH = BASE_DIR / 'lista-arreglar.csv'
TMDB_TOKEN = os.getenv('TMDB_API_TOKEN') or "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU"
HEADERS = {"Authorization": f"Bearer {TMDB_TOKEN}"}

def load_csv_mapping():
    mapping = {}
    if not CSV_PATH.exists():
        return mapping
    with open(CSV_PATH, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            title = row.get('Título en DVD Library (Asignado)')
            correct_id = row.get('ID TMDB REFERNCIA CORRECTA')
            if title and correct_id and correct_id.isdigit():
                mapping[title.strip()] = int(correct_id)
    return mapping

def fetch_movie_details(tmdb_id):
    url = f"https://api.themoviedb.org/3/movie/{tmdb_id}"
    resp = requests.get(url, headers=HEADERS, timeout=10)
    if resp.status_code == 200:
        return resp.json()
    return None

def download_poster(poster_path, tmdb_id):
    img_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
    resp = requests.get(img_url, timeout=10)
    if resp.status_code != 200:
        return None
    ext = os.path.splitext(poster_path)[1] or '.jpg'
    poster_file = POSTERS_DIR / f"{tmdb_id}{ext}"
    poster_file.write_bytes(resp.content)
    return poster_file

def replace_poster_in_js(content, title, new_path):
    # Find the movie block by title and replace the poster field if it is a placeholder
    pattern = rf'("title"\s*:\s*"{re.escape(title)}".*?"poster"\s*:\s*)"\.\/no-poster\.png"'
    repl = rf"\1\"{new_path}\""
    new_content, count = re.subn(pattern, repl, content, flags=re.DOTALL)
    return new_content, count

def main():
    csv_map = load_csv_mapping()
    with open(MOVIES_JS, 'r', encoding='utf-8') as f:
        js_content = f.read()
    updated = 0
    # Find all titles that currently have the placeholder poster
    placeholder_pattern = r'"title"\s*:\s*"([^"]+)"[^}]*"poster"\s*:\s*"\.\/no-poster\.png"'
    titles = re.findall(placeholder_pattern, js_content, flags=re.DOTALL)
    print(f'Found {len(titles)} movies with missing posters')
    for title in titles:
        tmdb_id = csv_map.get(title)
        if not tmdb_id:
            # Try to extract existing tmdbId from the same block
            tmdb_match = re.search(rf'"title"\s*:\s*"{re.escape(title)}".*?"tmdbId"\s*:\s*(\d+)', js_content, flags=re.DOTALL)
            if tmdb_match:
                tmdb_id = int(tmdb_match.group(1))
        if not tmdb_id:
            print(f'No TMDB ID found for "{title}"')
            continue
        details = fetch_movie_details(tmdb_id)
        if not details:
            print(f'Failed to fetch TMDB details for "{title}" (ID {tmdb_id})')
            continue
        poster_path = details.get('poster_path')
        if not poster_path:
            print(f'No poster path in TMDB data for "{title}"')
            continue
        poster_file = download_poster(poster_path, tmdb_id)
        if not poster_file:
            print(f'Failed to download poster for "{title}"')
            continue
        relative_path = f"./posters/{poster_file.name}"
        js_content, count = replace_poster_in_js(js_content, title, relative_path)
        if count > 0:
            updated += 1
            print(f'Updated poster for "{title}"')
    # Write back the modified movies.js
    with open(MOVIES_JS, 'w', encoding='utf-8') as f:
        f.write(js_content)
    print(f'Finished. Updated {updated} posters.')

if __name__ == '__main__':
    main()
