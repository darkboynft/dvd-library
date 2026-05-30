const fs = require('fs');
const appPath = 'c:/Users/G713/Downloads/VHS/vhs-library-main/assets/app.js';
let app = fs.readFileSync(appPath, 'utf8');

const newBlock = `    // Left Column: Poster + Button wrapper
    const leftCol = document.createElement('div');
    leftCol.className = 'detail-left-col';
    leftCol.style.display = 'flex';
    leftCol.style.flexDirection = 'column';
    leftCol.style.gap = '1.5rem';

    const posterContainer = document.createElement('div');
    posterContainer.className = 'detail-poster-container';
    
    const img = document.createElement('img');
    img.className = 'detail-poster';
    img.src = movie.poster;
    img.alt = movie.title;
    posterContainer.appendChild(img);
    
    leftCol.appendChild(posterContainer);

    if (movie.trailer) {
      const trailerBtn = document.createElement('a');
      trailerBtn.className = 'trailer-btn';
      trailerBtn.href = movie.trailer;
      trailerBtn.target = '_blank';
      trailerBtn.innerHTML = '🎬 Ver Tráiler';
      trailerBtn.style.marginTop = '0'; // removing margin since we use gap
      leftCol.appendChild(trailerBtn);
    }

    detailGrid.appendChild(leftCol);`;

app = app.replace(/\/\/ Left Column: Poster[\s\S]*?detailGrid\.appendChild\(posterCol\);/, newBlock);

fs.writeFileSync(appPath, app);
console.log('Patched app.js successfully');
