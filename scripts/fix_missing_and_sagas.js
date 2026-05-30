const fs = require('fs');
const https = require('https');

const TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU";
const WORKSPACE_DIR = "c:/Users/G713/Downloads/VHS/vhs-library-main";
const moviesPath = `${WORKSPACE_DIR}/assets/movies.js`;

let data = fs.readFileSync(moviesPath, 'utf8');
const match = data.match(/window\.movieData = (\[[\s\S]*\]);/);
if (!match) process.exit(1);

let movies = JSON.parse(match[1]);

// 1. Limpieza de Incorrecciones
movies = movies.filter(m => {
    // Delete duplicate "Hijo de los hombres" (año 2000)
    if (m.title.toLowerCase().includes('hijos de los hombres') || m.title.toLowerCase().includes('hijo de los hombres')) {
        if (m.year === 2000 || m.runtime === 'Desconocida') return false;
    }
    // Delete duplicate "Tortugas Ninja" (Orange Sky)
    if (m.title === 'Tortugas Ninja' || m.title === 'Las Tortugas Ninja 1') {
        if (m.productora && m.productora.includes('Orange Sky Golden Harvest') && !m.tmdbId) return false;
        if (m.poster && m.poster === './no-poster.png') return false;
    }
    return true;
});

// 2. Agrupación y Renombrado Masivo
movies.forEach(m => {
    let t = m.title;

    // --- SPIDER-MAN ---
    if (t === '4 Spider-Man: Lejos de Casa') m.title = 'Spider-Man 4: Lejos de Casa';
    else if (t === '5 Spider-Man: No Way Home') m.title = 'Spider-Man 5: No Way Home';
    else if (t === 'The Amazing Spider-Man 1' || t === 'The Amazing Spider-Man') m.title = 'Spider-Man The Amazing 1';
    else if (t === 'The Amazing Spider-Man 2') m.title = 'Spider-Man The Amazing 2';
    else if (t === 'Spider-Man: un nuevo universo' || t === '1 Spider-Man Un Nuevo Universo') m.title = 'Spider-Man Multiverso 1: Un nuevo universo';
    else if (t === 'Spider-Man: Cruzando el Multiverso' || t === '2 Spider-Man Cruzando el Multiverso') m.title = 'Spider-Man Multiverso 2: Cruzando el Multiverso';

    // --- LA PURGA ---
    else if (t === 'Anarchy: La noche de las bestias') m.title = 'La Purga 2: Anarchy';
    else if (t === 'Election: La noche de las bestias' || t.includes('Election')) m.title = 'La Purga 3: Election';
    else if (t === 'La primera purga: La noche de las bestias' || t.includes('Primera Purga')) m.title = 'La Purga 4: La primera purga';

    // --- JAMES BOND ---
    else if (t === '15 Alta tensión' || t === 'Alta tensión') m.title = 'James Bond 15: Alta tensión';
    else if (t === 'Quantum of Solace') m.title = 'James Bond 22: Quantum of Solace';
    else if (t === 'James Bond 007: al servicio secreto de su Majestad') m.title = 'James Bond 06: Al servicio secreto de su Majestad';

    // --- BATMAN ---
    else if (t === 'Batman') m.title = 'Batman 1';
    else if (t === 'Batman vuelve') m.title = 'Batman 2: Vuelve';
    else if (t === 'Batman Forever') m.title = 'Batman 3: Forever';
    else if (t === 'Batman y Robin') m.title = 'Batman 4: y Robin';
    else if (t === 'Batman: Capucha Roja') m.title = 'Batman Animación: Capucha Roja';
    else if (t === 'El hijo de Batman') m.title = 'Batman Animación: El hijo de Batman';
    else if (t === 'Batman contra Robin') m.title = 'Batman Animación: Batman contra Robin';
    else if (t === 'Batman: Mala sangre') m.title = 'Batman Animación: Mala sangre';
    else if (t === 'Batman: La máscara del fantasma') m.title = 'Batman Animación: La máscara del fantasma';
    else if (t === 'Batman del futuro: El regreso del Joker') m.title = 'Batman Animación: El regreso del Joker';
    else if (t === 'Batman: Gotham a Luz de Gas') m.title = 'Batman Animación: Gotham a Luz de Gas';
    else if (t === 'Batman: Guardián de Gotham') m.title = 'Batman Animación: Guardián de Gotham';
    else if (t === 'Batman Unlimited: Instinto animal') m.title = 'Batman Animación: Unlimited Instinto animal';
    else if (t === 'Batman Unlimited: Máquinas vs. Monstruos') m.title = 'Batman Animación: Unlimited Máquinas vs. Monstruos';
    else if (t === 'Batman vs. las Tortugas Ninja') m.title = 'Batman Animación: vs. las Tortugas Ninja';
    else if (t === 'Batman: Año Uno') m.title = 'Batman Animación: Año Uno';
    else if (t === 'Batman: El regreso del Caballero Oscuro, Parte 1') m.title = 'Batman Animación: El regreso del Caballero Oscuro Parte 1';
    else if (t === 'Feliz Mini-Bat-Navidad') m.title = 'Batman Animación: Feliz Mini-Bat-Navidad';

    // --- JOHN WICK ---
    else if (t === 'John Wick (Otro día para matar)') m.title = 'John Wick 1';
    else if (t === 'John Wick: Pacto de sangre') m.title = 'John Wick 2: Pacto de Sangre';
    else if (t === 'John Wick: Capítulo 3 - Parabellum') m.title = 'John Wick 3: Parabellum';
    else if (t === 'Ballerina' || t === '4 Ballerina') m.title = 'John Wick Spin-off: Ballerina';

    // --- PLANETA DE LOS SIMIOS ---
    else if (t === 'El origen del planeta de los simios') m.title = 'El planeta de los simios 1: El origen';
    else if (t === 'El amanecer del planeta de los simios') m.title = 'El planeta de los simios 2: El amanecer';
    else if (t === 'La guerra del planeta de los simios') m.title = 'El planeta de los simios 3: La guerra';

    // --- JUNGLA DE CRISTAL ---
    else if (t === 'La jungla 2: Alerta roja') m.title = 'Jungla de cristal 2: Alerta roja';

    // --- LA MOMIA ---
    else if (t === 'La momia') m.title = 'La momia 1';
    else if (t === 'El regreso de la momia') m.title = 'La momia 2: El regreso de la momia';

    // --- ALADDIN ---
    else if (t === 'Aladdin') m.title = 'Aladdin 1';
    else if (t === 'El retorno de Jafar') m.title = 'Aladdin 2: El retorno de Jafar';
    else if (t === 'Aladdín y el rey de los ladrones') m.title = 'Aladdin 3: El rey de los ladrones';

    // --- INDIANA JONES ---
    else if (t === 'En busca del arca perdida') m.title = 'Indiana Jones 1: En busca del arca perdida';

    // --- MEN IN BLACK ---
    else if (t === 'Hombres de negro II') m.title = 'Men in Black 2: Hombres de negro II';

    // --- RIDDICK ---
    else if (t === 'Pitch Black') m.title = 'Las crónicas de Riddick 1: Pitch Black';
    else if (t === 'Las crónicas de Riddick') m.title = 'Las crónicas de Riddick 2';

    // --- ALIEN ---
    else if (t === 'Alien, el octavo pasajero') m.title = 'Alien 1: El octavo pasajero';
    else if (t === 'Aliens: El regreso') m.title = 'Alien 2: El regreso';
    else if (t === 'Prometheus') m.title = 'Alien Precuela: Prometheus';

    // --- RED ---
    else if (t === 'RED') m.title = 'RED 1';
    else if (t === 'RED 2') m.title = 'RED 2';
});

// TMDB Fetchers
const countryMap = { 'US': 'Estados Unidos', 'GB': 'Reino Unido', 'ES': 'España', 'FR': 'Francia', 'JP': 'Japón', 'KR': 'Corea del Sur', 'DE': 'Alemania', 'IT': 'Italia', 'CA': 'Canadá', 'AU': 'Australia', 'MX': 'México', 'IN': 'India' };

const fetchTMDB = (id) => {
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

const fetchVideosFallback = (id) => {
    return new Promise((resolve) => {
        const url = `https://api.themoviedb.org/3/movie/${id}/videos?language=en-US`;
        https.get(url, { headers: { 'Authorization': `Bearer ${TMDB_TOKEN}` } }, (res) => {
            let body = '';
            res.on('data', c => body += c);
            res.on('end', () => {
                try { resolve(JSON.parse(body)); } catch (e) { resolve(null); }
            });
        }).on('error', () => resolve(null));
    });
};

const extractTrailer = (data) => {
    if (!data || !data.videos || !data.videos.results || data.videos.results.length === 0) return null;
    const trailers = data.videos.results.filter(v => v.site === 'YouTube' && v.type === 'Trailer');
    if (trailers.length > 0) return `https://www.youtube.com/watch?v=${trailers[0].key}`;
    const ytVideos = data.videos.results.filter(v => v.site === 'YouTube');
    if (ytVideos.length > 0) return `https://www.youtube.com/watch?v=${ytVideos[0].key}`;
    return null;
};

const downloadPoster = (url, path) => {
    return new Promise((resolve) => {
        https.get(url, (res) => {
            const file = fs.createWriteStream(path);
            res.pipe(file);
            file.on('finish', () => { file.close(); resolve(); });
        }).on('error', () => resolve());
    });
};

async function processNewMovies() {
    const newMovies = [
        { id: 1022789, name: 'Del revés 2 (Inside Out 2)', category: 'Dibujos', subCategory: 'PIXAR' },
        { id: 1498, name: 'Tortugas Ninja 2: El secreto de los mocos verdes', category: 'Aventura', subCategory: 'Las Tortugas Ninja' },
        { id: 447332, name: 'Un lugar tranquilo 1', category: 'Terror', subCategory: '' }
    ];

    for (let nm of newMovies) {
        // Avoid duplicate insertion
        if (movies.find(m => m.tmdbId === nm.id)) continue;
        
        const d = await fetchTMDB(nm.id);
        if (d) {
            let nat = 'Desconocida';
            if (d.production_countries && d.production_countries.length > 0) {
                nat = countryMap[d.production_countries[0].iso_3166_1] || d.production_countries[0].name;
            }
            
            let trailerLink = extractTrailer(d);
            if (!trailerLink) {
                const enVids = await fetchVideosFallback(nm.id);
                if (enVids && enVids.results) {
                    const t = enVids.results.find(v => v.site === 'YouTube' && v.type === 'Trailer') || enVids.results.find(v => v.site === 'YouTube');
                    if (t) trailerLink = `https://www.youtube.com/watch?v=${t.key}`;
                }
            }

            const movieObj = {
                title: nm.name,
                originalTitle: d.original_title,
                category: nm.category,
                subCategory: nm.subCategory,
                folderPath: `${nm.category}/${nm.name}.mp4`,
                tmdbId: d.id,
                year: d.release_date ? parseInt(d.release_date.substring(0,4)) : 2024,
                runtime: `${d.runtime || 90} min`,
                rating: `${(d.vote_average || 0).toFixed(1)}/10`,
                overview: d.overview || 'Sin sinopsis',
                poster: `./posters/${d.id}.jpg`,
                nationality: nat,
                trailer: trailerLink
            };
            
            if (d.genres && d.genres.length > 0) movieObj.genres = d.genres.slice(0,3).map(g => g.name);
            if (d.backdrop_path) movieObj.backdrop = `https://image.tmdb.org/t/p/w780${d.backdrop_path}`;
            if (d.credits) {
                const dir = d.credits.crew.find(c => c.job === 'Director');
                if (dir) movieObj.director = dir.name;
                if (d.credits.cast) movieObj.cast = d.credits.cast.slice(0,5).map(c=>c.name);
            }
            if (d.production_companies && d.production_companies.length > 0) {
                movieObj.productora = d.production_companies[0].name;
            }

            if (d.poster_path) {
                await downloadPoster(`https://image.tmdb.org/t/p/w500${d.poster_path}`, `${WORKSPACE_DIR}/posters/${d.id}.jpg`);
            }

            movies.push(movieObj);
            console.log(`Añadida nueva película: ${nm.name}`);
        }
    }

    const newJson = JSON.stringify(movies, null, 4);
    const newContent = `// Base de datos de DVDs generada automáticamente\nwindow.movieData = ${newJson};\n`;
    fs.writeFileSync(moviesPath, newContent, 'utf8');
    console.log('Finished all updates.');
}

processNewMovies().catch(console.error);
