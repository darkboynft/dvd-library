const fs = require('fs');
const https = require('https');
const TMDB_TOKEN = 'eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU';
const WORKSPACE_DIR = 'c:/Users/G713/Downloads/VHS/vhs-library-main';

async function run() {
    const moviesPath = `${WORKSPACE_DIR}/assets/movies.js`;
    let data = fs.readFileSync(moviesPath, 'utf8');
    const match = data.match(/window\.movieData = (\[[\s\S]*\]);/);
    if (!match) return;
    let movies = JSON.parse(match[1]);

    const fIdx = movies.findIndex(m => m.title.toLowerCase().includes('frankenstein') && !m.title.toLowerCase().includes('lady'));
    if (fIdx !== -1) {
        console.log('Fetching Frankenstein 3036...');
        const d = await new Promise((resolve) => {
            const url = `https://api.themoviedb.org/3/movie/3036?append_to_response=credits,videos&language=es-ES`;
            https.get(url, { headers: { 'Authorization': `Bearer ${TMDB_TOKEN}` } }, (res) => {
                let body = '';
                res.on('data', c => body += c);
                res.on('end', () => resolve(JSON.parse(body)));
            }).on('error', () => resolve(null));
        });

        if (d && !d.status_code) {
            movies[fIdx].tmdbId = d.id;
            movies[fIdx].year = 1994;
            movies[fIdx].overview = d.overview || movies[fIdx].overview;
            movies[fIdx].poster = `./posters/${d.id}.jpg`;
            if (d.videos && d.videos.results) {
                const tr = d.videos.results.find(v => v.site === 'YouTube' && v.type === 'Trailer');
                if (tr) movies[fIdx].trailer = `https://www.youtube.com/watch?v=${tr.key}`;
            }
            if (d.poster_path) {
                await new Promise((resolve) => {
                    https.get(`https://image.tmdb.org/t/p/w500${d.poster_path}`, (res) => {
                        const file = fs.createWriteStream(`${WORKSPACE_DIR}/posters/${d.id}.jpg`);
                        res.pipe(file);
                        file.on('finish', () => { file.close(); resolve(); });
                    });
                });
            }
        }
    }

    const newJson = JSON.stringify(movies, null, 4);
    const newContent = `// Base de datos de DVDs generada automáticamente\nwindow.movieData = ${newJson};\n`;
    fs.writeFileSync(moviesPath, newContent, 'utf8');

    // Force CSS update
    let css = fs.readFileSync(`${WORKSPACE_DIR}/assets/style.css`, 'utf8');
    
    // The user might not see the button because of caching. Let's add a z-index and display block to ensure visibility.
    css = css.replace(/\.trailer-btn\s*\{[^}]+\}/g, `.trailer-btn {
  display: flex !important;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  background: #0f6383 !important;
  color: white !important;
  text-decoration: none;
  padding: 0.8rem 1.5rem;
  border-radius: 50px;
  font-weight: 700;
  font-size: 1rem;
  box-shadow: 0 4px 15px rgba(15, 99, 131, 0.4);
  transition: var(--transition);
  margin-top: 1.5rem;
  width: 100%;
  z-index: 1000;
  position: relative;
}`);
    
    // In case the replacement didn't match because my previous script injected it differently, let's append it as fallback
    if (!css.includes('background: #0f6383 !important;')) {
        css += `\n.trailer-btn { display: flex !important; align-items: center; justify-content: center; gap: 0.5rem; background: #0f6383 !important; color: white !important; text-decoration: none; padding: 0.8rem 1.5rem; border-radius: 50px; font-weight: 700; font-size: 1rem; box-shadow: 0 4px 15px rgba(15, 99, 131, 0.4); transition: var(--transition); margin-top: 1.5rem; width: 100%; z-index: 1000; position: relative; }\n`;
    }

    fs.writeFileSync(`${WORKSPACE_DIR}/assets/style.css`, css);
    console.log('Fixed Frankenstein and CSS.');
}

run().catch(console.error);
