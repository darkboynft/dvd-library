import json
import subprocess
import os
import re
import sys

# Reconfigure stdout to use UTF-8 on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

WORKSPACE_DIR = r"c:\Users\G713\Downloads\VHS\vhs-library-main"
MOVIES_JS_PATH = os.path.join(WORKSPACE_DIR, "assets", "movies.js")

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
    
    seen_ids = set()
    seen_titles = set()
    deduped = []
    
    for m in movies:
        title = m.get('title')
        folder = m.get('folderPath')
        tmdb_id = m.get('tmdbId')
        
        # Deduplication criteria
        if tmdb_id and tmdb_id not in (0, "0", "null", None):
            if tmdb_id in seen_ids:
                print(f"Removing duplicate by TMDB ID: {title} ({tmdb_id})")
                continue
            seen_ids.add(tmdb_id)
        else:
            # Fallback duplicate check by title & folderPath
            key = (title, folder)
            if key in seen_titles:
                print(f"Removing duplicate by title/folder: {title}")
                continue
            seen_titles.add(key)
            
        deduped.append(m)
        
    print(f"Deduplicated from {len(movies)} to {len(deduped)} movies.")
    
    new_json = json.dumps(deduped, indent=4, ensure_ascii=False)
    new_content = f"// Base de datos de DVDs generada automáticamente\nwindow.movieData = {new_json};\n"
    with open(MOVIES_JS_PATH, 'w', encoding='utf-8') as f:
        f.write(new_content)
        
    print("Deduplication completed successfully!")

if __name__ == '__main__':
    main()
