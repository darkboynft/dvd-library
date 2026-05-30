import sys
import json
import os

# Paths
WORKSPACE_DIR = r"c:\Users\G713\Downloads\VHS\vhs-library-main"
MOVIES_JS_PATH = os.path.join(WORKSPACE_DIR, "assets", "movies.js")
CRAWLER_PY_PATH = os.path.join(WORKSPACE_DIR, "scripts", "crawler.py")
ARTIFACTS_DIR = r"C:\Users\G713\.gemini\antigravity\brain\138bbed5-ee77-4f6e-a4b3-1bde850092fa"
OUTPUT_PATH = os.path.join(ARTIFACTS_DIR, "comparacion_peliculas.md")

sys.path.append(os.path.join(WORKSPACE_DIR, "scripts"))
try:
    import crawler
except Exception as e:
    print(f"Error importing crawler: {e}")
    sys.exit(1)

def main():
    # 1. Parse tree to get original movies in sequential order
    print("Parsing raw tree...")
    raw_movies = crawler.parse_tree(crawler.RAW_TREE)
    print(f"Parsed {len(raw_movies)} raw movies.")

    # 2. Load current movies database
    print("Loading movies.js...")
    if not os.path.exists(MOVIES_JS_PATH):
        print(f"Error: {MOVIES_JS_PATH} not found.")
        sys.exit(1)

    with open(MOVIES_JS_PATH, 'r', encoding='utf-8') as f:
        js_content = f.read()
    
    start_idx = js_content.find('[')
    end_idx = js_content.rfind(']') + 1
    movies = json.loads(js_content[start_idx:end_idx])
    print(f"Loaded {len(movies)} movies from database.")

    # Double check alignment
    if len(raw_movies) != len(movies):
        print(f"Warning: Count mismatch! Raw = {len(raw_movies)}, DB = {len(movies)}")

    # 3. Generate Markdown Comparison
    md_lines = []
    md_lines.append("# Comparativa de Películas: Referencia Original vs Título Asignado")
    md_lines.append("")
    md_lines.append("Esta tabla muestra la correspondencia entre los archivos originales de tu biblioteca VHS (`Referencia de Archivo`) y los metadatos asignados actualmente en la base de datos de la biblioteca DVD (`Título en DVD Library`).")
    md_lines.append("")
    md_lines.append("> [!NOTE]")
    md_lines.append("> Las películas están ordenadas exactamente en la misma secuencia que aparecen en tu estructura de carpetas original. Esto te facilitará la revisión de arriba a abajo.")
    md_lines.append("")
    md_lines.append("> [!IMPORTANT]")
    md_lines.append("> Si detectas cualquier película que no corresponda, por favor indícame la **Línea/Número** de la tabla, la **Referencia de Archivo**, y el **Título Correcto (o ID de TMDB)** que deseas que le asigne.")
    md_lines.append("")
    md_lines.append("| Nº | Categoría / Subcategoría | Referencia de Archivo (Original) | Título en DVD Library (Asignado) | Año | ID TMDB | ¿Es Correcta? |")
    md_lines.append("|---:|:---|:---|:---|:---:|:---:|:---:|")

    mismatches_approx = 0
    for i in range(min(len(raw_movies), len(movies))):
        r = raw_movies[i]
        m = movies[i]
        
        # Simple check if they look very different to flag it visually
        raw_name_clean = crawler.clean_movie_title(r['raw_title']).lower().replace(" ", "")
        db_title_clean = m['title'].lower().replace(" ", "")
        
        flag = ""
        # If the clean names do not share a major substring, flag for attention
        if not (raw_name_clean in db_title_clean or db_title_clean in raw_name_clean):
            flag = " ⚠️ *Revisar*"
            mismatches_approx += 1
            
        category_str = f"{r['category']} / {r['subCategory']}"
        raw_file = r['raw_filename']
        db_title = m['title']
        db_year = m['year']
        tmdb_id = m.get('tmdbId', 'N/A')
        
        md_lines.append(f"| {i+1} | {category_str} | `{raw_file}` | **{db_title}**{flag} | {db_year} | `{tmdb_id}` | [ ] Sí / [ ] No |")

    md_lines.append("")
    md_lines.append(f"### Resumen de la Base de Datos")
    md_lines.append(f"- **Total de películas analizadas:** {len(movies)}")
    md_lines.append(f"- **Películas con posible discrepancia (marcadas con ⚠️):** {mismatches_approx}")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("## Instrucciones para corregir películas incorrectas")
    md_lines.append("Para corregir las películas que no coincidan, puedes escribir tu respuesta de la siguiente forma en el chat:")
    md_lines.append("```text")
    md_lines.append("Corrige las siguientes películas:")
    md_lines.append("- Línea 94: '04 El Ultimo Boy Scout.avi' debe ser 'El último boy scout' (TMDB ID: 9319)")
    md_lines.append("- Línea 112: '01 Arma Letal.avi' debe ser 'Arma letal' (1987)")
    md_lines.append("```")
    md_lines.append("Con esta información, actualizaré la base de datos y descargaré los posters y metadatos correctos automáticamente.")

    # Write to file
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        f.write("\n".join(md_lines))
        
    print(f"Successfully generated comparison table with {len(movies)} entries at {OUTPUT_PATH}")

if __name__ == '__main__':
    main()
