import json
import urllib.request
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
movies_path = 'assets/movies.js'

with open(movies_path, 'r', encoding='utf-8') as f:
    content = f.read()

match = re.search(r'window\.movieData = (\[.*\]);', content, re.DOTALL)
if match:
    movies = json.loads(match.group(1))
    for m in movies:
        if m.get('tmdbId') == 283115 or m.get('id') == 283115 or m.get('title') == 'Die Russen kommen':
            m['tmdbId'] = 332210
            m['id'] = 332210
            
            url = 'https://api.themoviedb.org/3/movie/332210?api_key=42b1064db9f91de0dc53244b2046ca9f&language=es-ES'
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            try:
                response = urllib.request.urlopen(req)
                data = json.loads(response.read().decode('utf-8'))
                
                m['title'] = data.get('title', 'Cigüeñas')
                m['originalTitle'] = data.get('original_title', 'Storks')
                m['overview'] = data.get('overview', m.get('overview'))
                m['poster'] = './posters/332210.jpg'
                
                poster_path_val = data.get('poster_path')
                if poster_path_val:
                    poster_url = f"https://image.tmdb.org/t/p/w500{poster_path_val}"
                    try:
                        poster_req = urllib.request.Request(poster_url, headers={'User-Agent': 'Mozilla/5.0'})
                        with urllib.request.urlopen(poster_req) as p_res, open('posters/332210.jpg', 'wb') as p_file:
                            p_file.write(p_res.read())
                        print('Downloaded Storks poster')
                    except Exception as e:
                        print(f'Error downloading Storks poster: {e}')
                
                # Update other fields...
                release_date = data.get('release_date')
                m['year'] = int(release_date[:4]) if release_date else 2016
                
                m['runtime'] = f"{data.get('runtime', 87)} min"
                m['rating'] = f"{data.get('vote_average', 0)}/10"
                if data.get('genres'):
                    m['genres'] = [g['name'] for g in data.get('genres', [])][:3]
                if data.get('production_companies'):
                    m['productora'] = data['production_companies'][0]['name']
                backdrop_path_val = data.get('backdrop_path')
                if backdrop_path_val:
                    m['backdrop'] = f"https://image.tmdb.org/t/p/w780{backdrop_path_val}"
            except Exception as e:
                print('Error API:', e)

    new_content = content[:match.start(1)] + json.dumps(movies, indent=2, ensure_ascii=False) + content[match.end(1):]
    with open(movies_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('Fixed Storks in movies.js')
