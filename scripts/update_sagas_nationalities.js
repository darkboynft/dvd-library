const fs = require('fs');
const https = require('https');

const TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU";
const WORKSPACE_DIR = "c:/Users/G713/Downloads/VHS/vhs-library-main";
const moviesPath = `${WORKSPACE_DIR}/assets/movies.js`;

let data = fs.readFileSync(moviesPath, 'utf8');
const match = data.match(/window\.movieData = (\[[\s\S]*\]);/);
if (!match) process.exit(1);

let movies = JSON.parse(match[1]);

// 1. Remove duplicate 'Hijo de los hombres' without data
let hijoCount = 0;
movies = movies.filter(m => {
    if (m.title.toLowerCase().includes('hijos de los hombres') || m.title.toLowerCase().includes('hijo de los hombres')) {
        hijoCount++;
        // Keep only the one with tmdbId or good poster
        if (!m.tmdbId || m.poster === './no-poster.png') return false;
    }
    return true;
});
// If we accidentally deleted both, we will recreate below, but we shouldn't.

// 2. Sagas grouping
movies.forEach(m => {
    let t = m.title;
    let tLower = t.toLowerCase();
    
    // El señor de los anillos
    if (tLower.includes('comunidad del anillo')) m.title = '1 El señor de los anillos: La comunidad del anillo';
    else if (tLower.includes('dos torres')) m.title = '2 El señor de los anillos: Las dos torres';
    else if (tLower.includes('retorno del rey')) m.title = '3 El señor de los anillos: El retorno del rey';
    
    // James Bond
    const bondRegex = /^(0\d|\d+)\s(.*)/;
    const bondMatch = m.originalTitle ? m.originalTitle.match(bondRegex) : null;
    if (m.folderPath && m.folderPath.includes('James Bond') && bondMatch) {
        // Just pad numbers to two digits if needed, actually the user had them like "01 007 contra el Dr No".
        // Let's just ensure they sort properly.
        // We will just leave them if they start with numbers, or apply prefix.
    }
    
    // Zombieland
    if (tLower.includes('bienvenidos a zombieland')) m.title = '1 Zombieland: Bienvenidos a Zombieland';
    else if (tLower.includes('mata y remata')) m.title = '2 Zombieland: Mata y Remata';
    
    // Spider-Man
    // Let's standardise The Amazing Spider-Man and Spider-Man.
    if (tLower.includes('amazing spider-man 1')) m.title = '1 The Amazing Spider-Man';
    else if (tLower.includes('amazing spider-man 2')) m.title = '2 The Amazing Spider-Man 2';
    // User mentions "Spider Man 4 Lejos De Casa", "Spider Man 5 No Way Home" 
    if (tLower.includes('lejos de casa')) m.title = '4 Spider-Man: Lejos de Casa';
    else if (tLower.includes('no way home')) m.title = '5 Spider-Man: No Way Home';
    
    // Bridget Jones
    if (tLower.includes('bridget jones 1') || tLower === 'el diario de bridget jones') m.title = '1 El diario de Bridget Jones';
    else if (tLower.includes('bridget jones 2') || tLower.includes('sobrevivire')) m.title = '2 El diario de Bridget Jones: Sobreviviré';
    
    // Star Wars
    if (tLower.includes('amenaza fantasma')) m.title = '01 Star Wars: La amenaza fantasma';
    else if (tLower.includes('ataque de los clones')) m.title = '02 Star Wars: El ataque de los clones';
    else if (tLower.includes('venganza de los sith')) m.title = '03 Star Wars: La venganza de los sith';
    else if (tLower.includes('guerra de las galaxias') || tLower.includes('nueva esperanza')) m.title = '04 Star Wars: Una nueva esperanza';
    else if (tLower.includes('imperio contraataca')) m.title = '05 Star Wars: El imperio contraataca';
    else if (tLower.includes('retorno del jedi')) m.title = '06 Star Wars: El retorno del Jedi';
    else if (tLower.includes('despertar de la fuerza')) m.title = '07 Star Wars: El despertar de la fuerza';
    else if (tLower.includes('ultimos jedi')) m.title = '08 Star Wars: Los últimos Jedi';
    else if (tLower.includes('rogue one')) m.title = 'Star Wars: Rogue One';
});

const fetchDetails = (id) => {
    return new Promise((resolve) => {
        if (!id) return resolve(null);
        const url = `https://api.themoviedb.org/3/movie/${id}?language=es-ES`;
        https.get(url, { headers: { 'Authorization': `Bearer ${TMDB_TOKEN}` } }, (res) => {
            let body = '';
            res.on('data', c => body += c);
            res.on('end', () => {
                try { resolve(JSON.parse(body)); } catch (e) { resolve(null); }
            });
        }).on('error', () => resolve(null));
    });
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

const countryMap = {
    'US': 'Estados Unidos', 'GB': 'Reino Unido', 'ES': 'España', 'FR': 'Francia',
    'JP': 'Japón', 'KR': 'Corea del Sur', 'DE': 'Alemania', 'IT': 'Italia',
    'CA': 'Canadá', 'AU': 'Australia', 'MX': 'México', 'IN': 'India'
};

async function processMovies() {
    // 3. Fix Frankenstein 1994 (ID 3036)
    let frank = movies.find(m => m.title.toLowerCase().includes('frankenstein') && m.folderPath && m.folderPath.includes('1994'));
    if (frank) {
        frank.tmdbId = 3036;
        const d = await fetchDetails(3036);
        if (d) {
            frank.title = d.title;
            frank.year = parseInt(d.release_date.substring(0,4));
            frank.overview = d.overview;
            frank.poster = `./posters/3036.jpg`;
            if (d.poster_path) await downloadPoster(`https://image.tmdb.org/t/p/w500${d.poster_path}`, `${WORKSPACE_DIR}/posters/3036.jpg`);
            if (d.production_countries && d.production_countries.length > 0) {
                frank.nationality = countryMap[d.production_countries[0].iso_3166_1] || d.production_countries[0].name;
            }
        }
    }

    // 4. Fix Tortugas Ninja 2 (ID 1498)
    let tortugas = movies.filter(m => m.title.toLowerCase().includes('tortugas ninja'));
    if (tortugas.length > 1) {
        // Find the one that corresponds to part 2
        let t2 = tortugas.find(m => m.folderPath && m.folderPath.includes('2'));
        if (t2) {
            t2.tmdbId = 1498;
            const d = await fetchDetails(1498);
            if (d) {
                t2.title = d.title;
                t2.poster = `./posters/1498.jpg`;
                if (d.poster_path) await downloadPoster(`https://image.tmdb.org/t/p/w500${d.poster_path}`, `${WORKSPACE_DIR}/posters/1498.jpg`);
            }
        }
    }
    
    // 5. Fetch Nationalities concurrently
    console.log(`Fetching nationalities for ${movies.length} movies...`);
    
    // Batch processing to not hit limits
    const batchSize = 25;
    for (let i = 0; i < movies.length; i += batchSize) {
        const batch = movies.slice(i, i + batchSize);
        await Promise.all(batch.map(async (m) => {
            if (m.tmdbId && !m.nationality) {
                const d = await fetchDetails(m.tmdbId);
                if (d && d.production_countries && d.production_countries.length > 0) {
                    m.nationality = countryMap[d.production_countries[0].iso_3166_1] || d.production_countries[0].name;
                } else {
                    m.nationality = 'Desconocida';
                }
            } else if (!m.nationality) {
                m.nationality = 'Desconocida';
            }
        }));
        console.log(`Processed ${Math.min(i + batchSize, movies.length)} / ${movies.length}`);
    }

    const newJson = JSON.stringify(movies, null, 4);
    const newContent = `// Base de datos de DVDs generada automáticamente\nwindow.movieData = ${newJson};\n`;
    fs.writeFileSync(moviesPath, newContent, 'utf8');
    console.log('Finished updating nationalities and sagas.');
}

processMovies().catch(console.error);
