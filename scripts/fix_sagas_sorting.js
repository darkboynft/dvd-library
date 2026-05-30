const fs = require('fs');

const WORKSPACE_DIR = "c:/Users/G713/Downloads/VHS/vhs-library-main";
const moviesPath = `${WORKSPACE_DIR}/assets/movies.js`;

let data = fs.readFileSync(moviesPath, 'utf8');
const match = data.match(/window\.movieData = (\[[\s\S]*\]);/);
if (!match) process.exit(1);

let movies = JSON.parse(match[1]);

// 1. Delete "Lady Frankenstein"
movies = movies.filter(m => !m.title.toLowerCase().includes('lady frankenstein'));

// 2. Fix Saga Naming to sort under their actual letters instead of numbers
movies.forEach(m => {
    let t = m.title;
    
    // Gru
    if (t === '1 Gru, mi villano favorito') m.title = 'Gru, mi villano favorito 1';
    else if (t === '2 Gru 2, mi villano favorito') m.title = 'Gru, mi villano favorito 2';
    else if (t === '3 Gru 3, mi villano favorito') m.title = 'Gru, mi villano favorito 3';
    else if (t === '3 Gru 3 Mi Villano Favorito') m.title = 'Gru, mi villano favorito 3';

    // El señor de los anillos
    if (t === '1 El señor de los anillos: La comunidad del anillo') m.title = 'El señor de los anillos 1: La comunidad del anillo';
    else if (t === '2 El señor de los anillos: Las dos torres') m.title = 'El señor de los anillos 2: Las dos torres';
    else if (t === '3 El señor de los anillos: El retorno del rey') m.title = 'El señor de los anillos 3: El retorno del rey';

    // Zombieland
    if (t === '1 Zombieland: Bienvenidos a Zombieland') m.title = 'Zombieland 1: Bienvenidos a Zombieland';
    else if (t === '2 Zombieland: Mata y Remata') m.title = 'Zombieland 2: Mata y Remata';

    // Spider-Man
    if (t === '1 The Amazing Spider-Man') m.title = 'The Amazing Spider-Man 1';
    else if (t === '2 The Amazing Spider-Man 2') m.title = 'The Amazing Spider-Man 2';
    
    // Star Wars
    if (t.startsWith('01 Star Wars:')) m.title = t.replace('01 Star Wars:', 'Star Wars 01:');
    else if (t.startsWith('02 Star Wars:')) m.title = t.replace('02 Star Wars:', 'Star Wars 02:');
    else if (t.startsWith('03 Star Wars:')) m.title = t.replace('03 Star Wars:', 'Star Wars 03:');
    else if (t.startsWith('04 Star Wars:')) m.title = t.replace('04 Star Wars:', 'Star Wars 04:');
    else if (t.startsWith('05 Star Wars:')) m.title = t.replace('05 Star Wars:', 'Star Wars 05:');
    else if (t.startsWith('06 Star Wars:')) m.title = t.replace('06 Star Wars:', 'Star Wars 06:');
    else if (t.startsWith('07 Star Wars:')) m.title = t.replace('07 Star Wars:', 'Star Wars 07:');
    else if (t.startsWith('08 Star Wars:')) m.title = t.replace('08 Star Wars:', 'Star Wars 08:');

    // Bridget Jones
    if (t === '1 El diario de Bridget Jones') m.title = 'El diario de Bridget Jones 1';
    else if (t === '2 El diario de Bridget Jones: Sobreviviré') m.title = 'El diario de Bridget Jones 2: Sobreviviré';
    
    // James Bond - if any were prefixed with numbers directly (like "01 007 contra el dr no")
    // Let's check original James Bond and fix them to "James Bond 01..."
    const bondRegex = /^(0\d|\d+)\s(.*)/;
    const bondMatch = m.title.match(bondRegex);
    if (m.folderPath && m.folderPath.includes('James Bond') && bondMatch) {
        // e.g. "01 007 contra el Dr No" -> "James Bond 01: 007 contra el Dr No"
        m.title = `James Bond ${bondMatch[1]}: ${bondMatch[2]}`;
    }
});

const newJson = JSON.stringify(movies, null, 4);
const newContent = `// Base de datos de DVDs generada automáticamente\nwindow.movieData = ${newJson};\n`;
fs.writeFileSync(moviesPath, newContent, 'utf8');
console.log('Finished updating saga names and removed Lady Frankenstein. Total movies:', movies.length);
