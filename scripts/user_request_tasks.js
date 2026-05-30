const fs = require('fs');
const https = require('https');

const TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU";
const WORKSPACE_DIR = "c:/Users/G713/Downloads/VHS/vhs-library-main";
const moviesPath = `${WORKSPACE_DIR}/assets/movies.js`;

let data = fs.readFileSync(moviesPath, 'utf8');
const match = data.match(/window\.movieData = (\[[\s\S]*\]);/);
if (!match) process.exit(1);

let movies = JSON.parse(match[1]);

// 1. Delete the 17 movies
const deleteList = [
  'origenes secretos', 'rey gitano', 'donde esta anne frank', 'el hobbit', 'los juegos del hambre',
  'casi leyendas', 'space jam nuevas leyendas', '7 el despertar de la fuerza', '8 los ultimos jedi',
  'ciguenias', 'batman ninja', 'batman, el regreso del caballero oscuro part2', 'star wars - clone wars. parte 2',
  'la mujer papa 02', 'lobo', 'el gran showman', 'posesion'
];

movies = movies.filter(m => {
  const t = m.originalTitle ? m.originalTitle.toLowerCase() : m.title.toLowerCase();
  const rawPath = m.folderPath ? m.folderPath.toLowerCase() : '';
  const searchT = t + " " + rawPath;
  for (let d of deleteList) {
    if (searchT.includes(d) || m.title.toLowerCase().includes(d.replace('.avi', ''))) return false;
  }
  return true;
});

// 2. Fix Gru Saga
movies.forEach(m => {
  const t = m.title.toLowerCase();
  if (t.includes('gru') && t.includes('villano')) {
    if (t === 'gru, mi villano favorito' || t === '1 gru, mi villano favorito') {
      m.title = '1 Gru, mi villano favorito';
    } else if (t.includes('gru 2')) {
      m.title = '2 Gru 2, mi villano favorito';
    } else if (t.includes('gru 3')) {
      m.title = '3 Gru 3, mi villano favorito';
    }
  }
});

// Helper for fetching TMDB data
const fetchTMDB = (query) => {
  return new Promise((resolve, reject) => {
    const url = `https://api.themoviedb.org/3/search/movie?query=${encodeURIComponent(query)}&language=es-ES`;
    https.get(url, { headers: { 'Authorization': `Bearer ${TMDB_TOKEN}` } }, (res) => {
      let body = '';
      res.on('data', c => body += c);
      res.on('end', () => {
        try {
          const json = JSON.parse(body);
          if (json.results && json.results.length > 0) resolve(json.results[0]);
          else resolve(null);
        } catch (e) { resolve(null); }
      });
    }).on('error', reject);
  });
};

const fetchDetails = (id) => {
  return new Promise((resolve, reject) => {
    const url = `https://api.themoviedb.org/3/movie/${id}?append_to_response=credits&language=es-ES`;
    https.get(url, { headers: { 'Authorization': `Bearer ${TMDB_TOKEN}` } }, (res) => {
      let body = '';
      res.on('data', c => body += c);
      res.on('end', () => resolve(JSON.parse(body)));
    }).on('error', reject);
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

// 3. Fetch missing 6 movies:
// We just add them directly if they aren't in there or find them and update them.
const missingList = [
  { search: 'La Arcadia de mi juventud', category: 'Dibujos', subCategory: 'Anime', folder: 'Anime/Capitán Harlock La Arcadia de mi juventud.avi' },
  { search: 'Frankenstein', year: 1994, category: 'Ciencia Ficción', subCategory: '', folder: 'Ciencia Ficción/Frankenstein (1994).avi' },
  { search: 'Children of Men', titleEs: 'Hijos de los hombres', category: 'Ciencia Ficción', folder: 'Ciencia Ficción/Hijo de los hombres.avi' },
  { search: 'Phineas and Ferb Mission Marvel', titleEs: 'Phineas y Ferb Misión Marvel', category: 'Dibujos', subCategory: 'Disney', folder: 'Disney/Phineas y Ferb Misión Marvel.avi' },
  { search: 'REC 4', category: 'Terror', subCategory: 'REC', folder: 'Terror/REC/REC 4.avi' },
  { search: 'Teenage Mutant Ninja Turtles', category: 'Aventura', subCategory: 'Las Tortugas Ninja', folder: 'Las Tortugas Ninja/Las Tortugas Ninja 1.avi', query: 'Teenage Mutant Ninja Turtles 1990' } // Might be the 1990 one
];

async function run() {
  for (let item of missingList) {
    console.log('Fetching', item.search);
    
    // Check if it's already in the DB and just missing poster, or totally missing.
    let target = movies.find(m => m.title.toLowerCase().includes(item.search.toLowerCase()) || 
                                  (item.titleEs && m.title.toLowerCase().includes(item.titleEs.toLowerCase())) ||
                                  (m.originalTitle && m.originalTitle.toLowerCase().includes(item.search.toLowerCase())));
                                  
    if (!target) {
        // Find by folder
        target = movies.find(m => m.folderPath && m.folderPath.includes(item.search));
    }
    
    if (!target) {
        console.log('Not found in DB, creating new entry for', item.search);
        target = {
            title: item.titleEs || item.search,
            category: item.category,
            subCategory: item.subCategory,
            folderPath: item.folder
        };
        movies.push(target);
    }
    
    const searchStr = item.query || item.search;
    const searchRes = await fetchTMDB(searchStr);
    
    if (searchRes) {
      const details = await fetchDetails(searchRes.id);
      target.tmdbId = searchRes.id;
      target.title = details.title || target.title;
      target.originalTitle = details.original_title;
      target.overview = details.overview || 'Sin sinopsis disponible.';
      target.poster = `./posters/${searchRes.id}.jpg`;
      target.year = details.release_date ? parseInt(details.release_date.substring(0,4)) : 2000;
      target.runtime = `${details.runtime || 90} min`;
      target.rating = `${(details.vote_average || 0).toFixed(1)}/10`;
      if (details.genres && details.genres.length) target.genres = details.genres.slice(0,3).map(g => g.name);
      if (details.backdrop_path) target.backdrop = `https://image.tmdb.org/t/p/w780${details.backdrop_path}`;
      if (details.credits) {
          const dir = details.credits.crew.find(c => c.job === 'Director');
          if (dir) target.director = dir.name;
          if (details.credits.cast) target.cast = details.credits.cast.slice(0,5).map(c=>c.name);
      }
      if (details.production_companies && details.production_companies.length) {
          target.productora = details.production_companies[0].name;
      }
      
      if (details.poster_path) {
          await downloadPoster(`https://image.tmdb.org/t/p/w500${details.poster_path}`, `${WORKSPACE_DIR}/posters/${searchRes.id}.jpg`);
          console.log('Downloaded poster for', target.title);
      }
    } else {
        console.log('TMDB Search failed for', searchStr);
    }
  }

  const newJson = JSON.stringify(movies, null, 4);
  const newContent = `// Base de datos de DVDs generada automáticamente\nwindow.movieData = ${newJson};\n`;
  fs.writeFileSync(moviesPath, newContent, 'utf8');
  console.log('Finished updates, total movies:', movies.length);
}

run();
