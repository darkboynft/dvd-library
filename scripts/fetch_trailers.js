const fs = require('fs');
const https = require('https');

const TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU";
const WORKSPACE_DIR = "c:/Users/G713/Downloads/VHS/vhs-library-main";
const moviesPath = `${WORKSPACE_DIR}/assets/movies.js`;

let data = fs.readFileSync(moviesPath, 'utf8');
const match = data.match(/window\.movieData = (\[[\s\S]*\]);/);
if (!match) process.exit(1);

let movies = JSON.parse(match[1]);

const fetchVideos = (id) => {
    return new Promise((resolve) => {
        // Fetching with es-ES first
        const url = `https://api.themoviedb.org/3/movie/${id}/videos?language=es-ES`;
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
    if (!data || !data.results || data.results.length === 0) return null;
    const trailers = data.results.filter(v => v.site === 'YouTube' && v.type === 'Trailer');
    if (trailers.length > 0) {
        // prefer official ones if possible, but first one is fine
        return `https://www.youtube.com/watch?v=${trailers[0].key}`;
    }
    // Fallback to any YouTube video (Teaser, Clip) if no trailer
    const ytVideos = data.results.filter(v => v.site === 'YouTube');
    if (ytVideos.length > 0) {
        return `https://www.youtube.com/watch?v=${ytVideos[0].key}`;
    }
    return null;
};

async function processTrailers() {
    console.log(`Fetching trailers for ${movies.length} movies...`);
    
    let count = 0;
    const batchSize = 10;
    for (let i = 0; i < movies.length; i += batchSize) {
        const batch = movies.slice(i, i + batchSize);
        await Promise.all(batch.map(async (m) => {
            if (m.tmdbId && !m.trailer) {
                let vids = await fetchVideos(m.tmdbId);
                let link = extractTrailer(vids);
                
                if (!link) {
                    // fallback to en-US
                    vids = await fetchVideosFallback(m.tmdbId);
                    link = extractTrailer(vids);
                }
                
                if (link) {
                    m.trailer = link;
                    count++;
                }
            } else if (m.trailer) {
                count++;
            }
        }));
        console.log(`Processed ${Math.min(i + batchSize, movies.length)} / ${movies.length}`);
    }

    const newJson = JSON.stringify(movies, null, 4);
    const newContent = `// Base de datos de DVDs generada automáticamente\nwindow.movieData = ${newJson};\n`;
    fs.writeFileSync(moviesPath, newContent, 'utf8');
    console.log(`Finished fetching trailers. Found trailers for ${count} movies.`);
}

processTrailers().catch(console.error);
