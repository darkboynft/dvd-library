const fs = require('fs');
const https = require('https');

const TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU";

const moviesPath = 'assets/movies.js';
const data = fs.readFileSync(moviesPath, 'utf8');

const match = data.match(/window\.movieData = (\[[\s\S]*\]);/);
if (match) {
    const movies = JSON.parse(match[1]);
    
    const options = {
        hostname: 'api.themoviedb.org',
        path: '/3/movie/332210?append_to_response=credits&language=es-ES',
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${TMDB_TOKEN}`,
            'Accept': 'application/json'
        }
    };
    
    const req = https.request(options, (res) => {
        let body = '';
        res.on('data', chunk => body += chunk);
        res.on('end', () => {
            const tmdbData = JSON.parse(body);
            
            movies.forEach(m => {
                if (m.tmdbId === 283115 || m.title === 'Die Russen kommen' || m.originalTitle === 'Ciguenias') {
                    m.title = tmdbData.title || 'Cigüeñas';
                    m.originalTitle = tmdbData.original_title || 'Storks';
                    m.tmdbId = 332210;
                    m.overview = tmdbData.overview || '';
                    m.poster = './posters/332210.jpg';
                    
                    if (tmdbData.release_date) m.year = parseInt(tmdbData.release_date.substring(0, 4));
                    if (tmdbData.runtime) m.runtime = `${tmdbData.runtime} min`;
                    if (tmdbData.vote_average) m.rating = `${tmdbData.vote_average.toFixed(1)}/10`;
                    if (tmdbData.genres && tmdbData.genres.length) m.genres = tmdbData.genres.slice(0,3).map(g => g.name);
                    
                    if (tmdbData.backdrop_path) m.backdrop = `https://image.tmdb.org/t/p/w780${tmdbData.backdrop_path}`;
                    
                    if (tmdbData.credits) {
                        const director = tmdbData.credits.crew.find(c => c.job === 'Director');
                        if (director) m.director = director.name;
                        
                        if (tmdbData.credits.cast) {
                            m.cast = tmdbData.credits.cast.slice(0, 5).map(c => c.name);
                        }
                    }
                    console.log('Fixed metadata for Storks');
                    
                    // Download poster
                    if (tmdbData.poster_path) {
                        const file = fs.createWriteStream('./posters/332210.jpg');
                        https.get(`https://image.tmdb.org/t/p/w500${tmdbData.poster_path}`, (imgRes) => {
                            imgRes.pipe(file);
                            file.on('finish', () => {
                                file.close();
                                console.log('Downloaded poster for Storks');
                                
                                // Write movies.js
                                const newJson = JSON.stringify(movies, null, 4);
                                const newContent = `// Base de datos de DVDs generada automáticamente\nwindow.movieData = ${newJson};\n`;
                                fs.writeFileSync(moviesPath, newContent, 'utf8');
                                console.log('Saved movies.js');
                            });
                        });
                    } else {
                        const newJson = JSON.stringify(movies, null, 4);
                        const newContent = `// Base de datos de DVDs generada automáticamente\nwindow.movieData = ${newJson};\n`;
                        fs.writeFileSync(moviesPath, newContent, 'utf8');
                        console.log('Saved movies.js');
                    }
                }
            });
        });
    });
    
    req.on('error', (e) => {
        console.error(e);
    });
    
    req.end();
}
