const fs = require('fs');
const https = require('https');

const path = 'c:/Users/G713/Downloads/VHS/vhs-library-main';
const TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU";

async function run() {
    // 1. UPDATE INDEX.HTML
    let html = fs.readFileSync(path + '/index.html', 'utf8');
    if (!html.includes('id="genreFilter"')) {
        const genreHtml = `          <div class="filter-wrapper">
            <label for="genreFilter">Género</label>
            <select id="genreFilter">
              <option value="">Cargando...</option>
            </select>
          </div>\n`;
        html = html.replace('<div class="filters-grid">\n', '<div class="filters-grid">\n' + genreHtml);
        fs.writeFileSync(path + '/index.html', html, 'utf8');
    }

    // 2. UPDATE STYLE.CSS
    let css = fs.readFileSync(path + '/assets/style.css', 'utf8');
    css = css.replace(/grid-template-columns:\s*repeat\(4,\s*1fr\);/g, 'grid-template-columns: repeat(5, 1fr);');
    fs.writeFileSync(path + '/assets/style.css', css, 'utf8');

    // 3. UPDATE APP.JS
    let app = fs.readFileSync(path + '/assets/app.js', 'utf8');
    
    // a) Populate logic
    if (!app.includes('genreFilter.appendChild(opt);')) {
        const popTarget = 'subCategoryFilter.appendChild(opt);\n    });';
        const popReplacement = popTarget + `\n\n    // Populate Genres
    const genreSet = new Set();
    movies.forEach(m => {
      if (m.genres) {
        m.genres.forEach(g => genreSet.add(g));
      }
    });
    
    const genreFilter = document.getElementById('genreFilter');
    if (genreFilter) {
      genreFilter.innerHTML = '<option value="">Todos</option>';
      Array.from(genreSet).sort().forEach(g => {
        const opt = document.createElement('option');
        opt.value = g;
        opt.textContent = g;
        genreFilter.appendChild(opt);
      });
    }`;
        app = app.replace(/subCategoryFilter\.appendChild\(opt\);\s*\}\);/, popReplacement);
    }
    
    // b) Add filter DOM reference
    if (!app.includes('genreFilter = document.getElementById(\'genreFilter\')')) {
        app = app.replace(/const orderFilter = document\.getElementById\('orderFilter'\);/, "const orderFilter = document.getElementById('orderFilter');\n  const genreFilter = document.getElementById('genreFilter');");
    }
    
    // c) Filtering logic
    if (!app.includes('const matchesGenre')) {
        app = app.replace(/const catVal = categoryFilter\.value;/, "const catVal = categoryFilter.value;\n    const genreVal = genreFilter ? genreFilter.value : '';");
        app = app.replace(/const matchesSubCat = subCatVal === '' \|\| movie\.subCategory === subCatVal;/, "const matchesSubCat = subCatVal === '' || movie.subCategory === subCatVal;\n      const matchesGenre = genreVal === '' || (movie.genres && movie.genres.includes(genreVal));");
        app = app.replace(/return matchesSearch && matchesCat && matchesSubCat && matchesYear;/, "return matchesSearch && matchesCat && matchesSubCat && matchesYear && matchesGenre;");
    }

    // d) Remove backdrop rendering safely
    app = app.replace(/if\s*\(movie\.backdrop\)\s*\{[\s\S]*?modalContent\.appendChild\(backdrop\);\s*\}/, '');
    
    fs.writeFileSync(path + '/assets/app.js', app, 'utf8');

    // 4. UPDATE MOVIES.JS
    let data = fs.readFileSync(path + '/assets/movies.js', 'utf8');
    const match = data.match(/window\.movieData = (\[[\s\S]*\]);/);
    if (!match) return;
    let movies = JSON.parse(match[1]);

    const newIds = [
        { id: 158015, name: 'La Purga 1: La noche de las bestias', cat: 'Terror', subCat: 'La Purga' },
        { id: 22, name: 'Piratas del Caribe 1: La maldición de la Perla Negra', cat: 'Aventura', subCat: 'Piratas del Caribe' },
        { id: 9896, name: 'Ratas a la carrera', cat: 'Comedia', subCat: '' },
        { id: 3122, name: 'Star Wars: The Clone Wars', cat: 'Ciencia Ficción', subCat: 'Star Wars' }
    ];

    const fetchMovie = (id) => {
        return new Promise((resolve) => {
            const url = `https://api.themoviedb.org/3/movie/${id}?append_to_response=credits,videos&language=es-ES`;
            https.get(url, { headers: { 'Authorization': `Bearer ${TMDB_TOKEN}` } }, (res) => {
                let body = '';
                res.on('data', c => body += c);
                res.on('end', () => {
                    try { resolve(JSON.parse(body)); } catch (e) { resolve(null); }
                });
            }).on('error', () => resolve(null));
        });
    };

    for (let nm of newIds) {
        if (movies.find(m => m.tmdbId === nm.id || m.title === nm.name)) continue;
        const d = await fetchMovie(nm.id);
        if (d && !d.status_code) {
            let nat = 'Estados Unidos';
            if (d.production_countries && d.production_countries.length > 0) nat = d.production_countries[0].name;
            
            let trailerLink = null;
            if (d.videos && d.videos.results) {
                const tr = d.videos.results.find(v => v.site === 'YouTube' && v.type === 'Trailer');
                if (tr) trailerLink = `https://www.youtube.com/watch?v=${tr.key}`;
            }

            const movieObj = {
                title: nm.name,
                originalTitle: d.original_title,
                category: nm.cat,
                subCategory: nm.subCat,
                folderPath: `${nm.cat}/${nm.name}.mp4`,
                year: d.release_date ? parseInt(d.release_date.substring(0,4)) : 2000,
                runtime: `${d.runtime || 90} min`,
                rating: `${(d.vote_average || 0).toFixed(1)}/10`,
                overview: d.overview || 'Sin sinopsis',
                poster: `./posters/${d.id}.jpg`,
                nationality: nat,
                trailer: trailerLink,
                productora: (d.production_companies && d.production_companies.length > 0) ? d.production_companies[0].name : 'Desconocida'
            };
            if (d.genres && d.genres.length > 0) movieObj.genres = d.genres.slice(0,3).map(g => g.name);
            if (d.credits) {
                const dir = d.credits.crew.find(c => c.job === 'Director');
                if (dir) movieObj.director = dir.name;
                if (d.credits.cast) movieObj.cast = d.credits.cast.slice(0,5).map(c=>c.name);
            }

            if (d.poster_path) {
                await new Promise((resolve) => {
                    https.get(`https://image.tmdb.org/t/p/w500${d.poster_path}`, (res) => {
                        const file = fs.createWriteStream(`${path}/posters/${d.id}.jpg`);
                        res.pipe(file);
                        file.on('finish', () => { file.close(); resolve(); });
                    });
                });
            }
            movies.push(movieObj);
            console.log(`Añadida: ${nm.name}`);
        }
    }

    // Clean up backdrop and tmdbId
    movies.forEach(m => {
        delete m.backdrop;
        delete m.tmdbId;
    });

    const newJson = JSON.stringify(movies, null, 4);
    const newContent = `// Base de datos de DVDs generada automáticamente\nwindow.movieData = ${newJson};\n`;
    fs.writeFileSync(path + '/assets/movies.js', newContent, 'utf8');
    
    console.log('All changes applied successfully');
}

run().catch(console.error);
