const fs = require('fs');
const https = require('https');

const TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU";
const WORKSPACE_DIR = "c:/Users/G713/Downloads/VHS/vhs-library-main";

async function fixMovies() {
    const moviesPath = `${WORKSPACE_DIR}/assets/movies.js`;
    let data = fs.readFileSync(moviesPath, 'utf8');
    const match = data.match(/window\.movieData = (\[[\s\S]*\]);/);
    if (!match) return;
    let movies = JSON.parse(match[1]);

    // Delete bad Tortugas Ninja
    movies = movies.filter(m => {
        if (m.title === 'Tortugas Ninja' || m.title === 'Las Tortugas Ninja 1') {
            if (m.productora && m.productora.includes('Orange Sky Golden Harvest / Mirage Studios')) return false;
        }
        return true;
    });

    // Add TMDB 1497
    if (!movies.find(m => m.tmdbId === 1497)) {
        console.log('Adding TMDB 1497...');
        const d = await new Promise((resolve) => {
            const url = `https://api.themoviedb.org/3/movie/1497?append_to_response=credits,videos&language=es-ES`;
            https.get(url, { headers: { 'Authorization': `Bearer ${TMDB_TOKEN}` } }, (res) => {
                let body = '';
                res.on('data', c => body += c);
                res.on('end', () => {
                    try { resolve(JSON.parse(body)); } catch (e) { resolve(null); }
                });
            }).on('error', () => resolve(null));
        });

        if (d) {
            let nat = 'Estados Unidos';
            
            let trailerLink = null;
            if (d.videos && d.videos.results && d.videos.results.length > 0) {
                const trailers = d.videos.results.filter(v => v.site === 'YouTube' && v.type === 'Trailer');
                if (trailers.length > 0) trailerLink = `https://www.youtube.com/watch?v=${trailers[0].key}`;
            }

            if (!trailerLink) {
                const enVids = await new Promise((resolve) => {
                    const url = `https://api.themoviedb.org/3/movie/1497/videos?language=en-US`;
                    https.get(url, { headers: { 'Authorization': `Bearer ${TMDB_TOKEN}` } }, (res) => {
                        let body = '';
                        res.on('data', c => body += c);
                        res.on('end', () => {
                            try { resolve(JSON.parse(body)); } catch (e) { resolve(null); }
                        });
                    }).on('error', () => resolve(null));
                });
                if (enVids && enVids.results) {
                    const t = enVids.results.find(v => v.site === 'YouTube' && v.type === 'Trailer') || enVids.results.find(v => v.site === 'YouTube');
                    if (t) trailerLink = `https://www.youtube.com/watch?v=${t.key}`;
                }
            }

            const nm = {
                title: 'Tortugas Ninja 2: El secreto de los mocos verdes',
                originalTitle: d.original_title,
                category: 'Aventura',
                subCategory: 'Las Tortugas Ninja',
                folderPath: `Aventura/Las Tortugas Ninja 2 (El secreto de los mocos verdes).mp4`,
                tmdbId: d.id,
                year: 1991,
                runtime: `${d.runtime || 90} min`,
                rating: `${(d.vote_average || 0).toFixed(1)}/10`,
                overview: d.overview || 'Sin sinopsis',
                poster: `./posters/${d.id}.jpg`,
                nationality: nat,
                trailer: trailerLink,
                productora: (d.production_companies && d.production_companies.length > 0) ? d.production_companies[0].name : 'Desconocida'
            };
            if (d.genres && d.genres.length > 0) nm.genres = d.genres.slice(0,3).map(g => g.name);
            if (d.backdrop_path) nm.backdrop = `https://image.tmdb.org/t/p/w780${d.backdrop_path}`;
            
            movies.push(nm);
            
            if (d.poster_path) {
                await new Promise((resolve) => {
                    https.get(`https://image.tmdb.org/t/p/w500${d.poster_path}`, (res) => {
                        const file = fs.createWriteStream(`${WORKSPACE_DIR}/posters/${d.id}.jpg`);
                        res.pipe(file);
                        file.on('finish', () => { file.close(); resolve(); });
                    }).on('error', () => resolve());
                });
            }
        }
    }

    const newJson = JSON.stringify(movies, null, 4);
    const newContent = `// Base de datos de DVDs generada automáticamente\nwindow.movieData = ${newJson};\n`;
    fs.writeFileSync(moviesPath, newContent, 'utf8');
    console.log('Fixed movies.js');
}

function fixAppJs() {
    const appPath = `${WORKSPACE_DIR}/assets/app.js`;
    let app = fs.readFileSync(appPath, 'utf8');
    
    // Remove trailer logic from wherever it is now
    const trailerRegex1 = /\/\/ 6\. TRÁILER BOTÓN\n\s*if\s*\(movie\.trailer\)\s*\{\n\s*const\s*trailerBtn[^}]+\}\n/g;
    const trailerRegex2 = /if\s*\(movie\.trailer\)\s*\{\n\s*const\s*trailerBtn[^}]+\}\n/g;
    
    app = app.replace(trailerRegex1, '');
    app = app.replace(trailerRegex2, '');
    
    // Inject it EXACTLY into posterCol
    const target = 'posterCol.appendChild(img);';
    const replacement = target + '\n\n    if (movie.trailer) {\n      const trailerBtn = document.createElement(\'a\');\n      trailerBtn.className = \'trailer-btn\';\n      trailerBtn.href = movie.trailer;\n      trailerBtn.target = \'_blank\';\n      trailerBtn.innerHTML = \'🎬 Ver Tráiler\';\n      posterCol.appendChild(trailerBtn);\n    }\n';
    
    if (app.includes(target)) {
        app = app.replace(target, replacement);
        fs.writeFileSync(appPath, app, 'utf8');
        console.log('Fixed app.js');
    }
}

function fixStyleCss() {
    const stylePath = `${WORKSPACE_DIR}/assets/style.css`;
    let css = fs.readFileSync(stylePath, 'utf8');
    
    // Trailer button color
    css = css.replace(/background:\s*(linear-gradient[^;]+|#167393);/g, function(match, p1, offset, string) {
        if (string.substring(Math.max(0, offset - 50), offset).includes('.trailer-btn {')) {
            return 'background: #0f6383;';
        }
        return match;
    });
    
    // Desktop popup sizing (80%)
    if (!css.includes('@media (min-width: 901px) {\n  .controls-container {')) {
        const desktopStyles = '\n@media (min-width: 901px) {\n  .controls-container {\n    top: 10% !important;\n    left: 10% !important;\n    right: 10% !important;\n    bottom: 10% !important;\n    border-radius: 24px !important;\n  }\n}\n';
        css += desktopStyles;
    }
    
    fs.writeFileSync(stylePath, css, 'utf8');
    console.log('Fixed style.css');
}

async function run() {
    await fixMovies();
    fixAppJs();
    fixStyleCss();
}

run().catch(console.error);
