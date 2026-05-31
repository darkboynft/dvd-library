/*
  =========================================
  FRUTIGER AERO DVD LIBRARY CONTROLLER (app.js)
  =========================================
  Handles:
  - Dynamic filtering (Search, Category, Subcategory, Year)
  - Interactive sorting (Alphabetical, Release Year, Rating)
  - Responsive card rendering with DVD spin effects
  - Populating dropdown selects from dataset automatically
  - Glassmorphic modal with rich metadata (Backdrops, badging, tree-path)
  - Keyboard & Mouse navigation between popup items
  - Responsive column management and search feedback
*/

document.addEventListener('DOMContentLoaded', () => {
  // DOM Elements
  const root = document.getElementById('root');
  const searchBar = document.getElementById('searchBar');
  const categoryFilter = document.getElementById('categoryFilter');
  const subCategoryFilter = document.getElementById('subCategoryFilter');
  const yearFilter = document.getElementById('yearFilter');
  const orderFilter = document.getElementById('orderFilter');
  const genreFilter = document.getElementById('genreFilter');
  const moviesCount = document.getElementById('moviesCount');
  const clearFiltersBtn = document.getElementById('clearFiltersBtn');
  
  // Modal DOM Elements
  const modalOverlay = document.getElementById('modalOverlay');
  const modalContent = document.getElementById('modalContent');
  const modalCloseBtn = document.getElementById('modalCloseBtn');
  const modalNavPrev = document.getElementById('modalNavPrev');
  const modalNavNext = document.getElementById('modalNavNext');

  // Mobile Filter DOM Elements
  const mobileFilterBtn = document.getElementById('mobileFilterBtn');
  const closeMobileFiltersBtn = document.getElementById('closeMobileFiltersBtn');
  const applyFiltersBtn = document.getElementById('applyFiltersBtn');
  const controlsContainer = document.querySelector('.controls-container');

  if (!root) return;

  // Local state
  let movies = [];
  let filteredMovies = [];
  let currentMovieIndex = -1; // Index relative to the currently filteredMovies array

  // Initialize and load movies
  const init = () => {
    // Read from window.movieData
    const rawData = window.movieData || [];
    
    // Assign local index id to each movie for steady navigation
    movies = rawData.map((m, idx) => ({
      ...m,
      id: idx,
      title: m.title || 'Título Desconocido',
      originalTitle: m.originalTitle || m.title || '',
      category: m.category || 'Sin Categoría',
      subCategory: m.subCategory || 'Sin Subcategoría',
      director: m.director || 'Desconocido',
      year: m.year ? parseInt(m.year) : 2000,
      cast: Array.isArray(m.cast) ? m.cast : [],
      overview: m.overview || 'Sin sinopsis disponible.',
      poster: m.poster || './no-poster.png',
      folderPath: m.folderPath || '',
      productora: m.productora || 'Desconocida',
      runtime: m.runtime || 'Desconocida',
      rating: m.rating || 'Desconocida',
      genres: Array.isArray(m.genres) ? m.genres : [m.category || 'Desconocido'],
      backdrop: m.backdrop || ''
    }));

    filteredMovies = [...movies];

    // Populate advanced filters dynamically
    populateFilters();

    // Render original state
    applyFiltersAndSort();
    
    // Attach main action listeners
    // Attach main action listeners
    searchBar.addEventListener('input', applyFiltersAndSort);
    categoryFilter.addEventListener('change', applyFiltersAndSort);
    subCategoryFilter.addEventListener('change', applyFiltersAndSort);
    yearFilter.addEventListener('change', applyFiltersAndSort);
    orderFilter.addEventListener('change', applyFiltersAndSort);
    genreFilter.addEventListener('change', applyFiltersAndSort);
    
    clearFiltersBtn.addEventListener('click', resetAllFilters);

    // Mobile filters panel interactions
    if (mobileFilterBtn && controlsContainer) {
      mobileFilterBtn.addEventListener('click', () => {
        controlsContainer.classList.add('active');
        document.body.classList.add('mobile-filters-open');
      });
    }

    const closeMobileFilters = () => {
      if (controlsContainer) {
        controlsContainer.classList.remove('active');
      }
      document.body.classList.remove('mobile-filters-open');
    };

    if (closeMobileFiltersBtn) {
      closeMobileFiltersBtn.addEventListener('click', closeMobileFilters);
    }

    if (applyFiltersBtn) {
      applyFiltersBtn.addEventListener('click', closeMobileFilters);
    }

    // Modal listeners
    modalCloseBtn.addEventListener('click', closeModal);
    modalOverlay.addEventListener('click', (e) => {
      if (e.target === modalOverlay) closeModal();
    });

    modalNavPrev.addEventListener('click', () => navigateModal(-1));
    modalNavNext.addEventListener('click', () => navigateModal(1));

    // Keyboard controls
    window.addEventListener('keydown', (e) => {
      if (!modalOverlay.classList.contains('active')) return;
      if (e.key === 'ArrowLeft') {
        navigateModal(-1);
      } else if (e.key === 'ArrowRight') {
        navigateModal(1);
      } else if (e.key === 'Escape') {
        closeModal();
      }
    });
  };

  // Populate Filter Select Elements with Unique Values
  const populateFilters = () => {
    // Extract unique categories
    const categories = [...new Set(movies.map(m => m.category).filter(Boolean))].sort();
    categoryFilter.innerHTML = '<option value="">Todas las categorías</option>' + 
      categories.map(c => `<option value="${c}">${c}</option>`).join('');

    // Extract unique subcategories
    const subcategories = [...new Set(movies.map(m => m.subCategory).filter(Boolean))].sort();
    subCategoryFilter.innerHTML = '<option value="">Todas las subcategorías</option>' + 
      subcategories.map(s => `<option value="${s}">${s}</option>`).join('');

    // Extract unique years (sorted descending)
    const years = [...new Set(movies.map(m => m.year).filter(y => y > 0))].sort((a, b) => b - a);
    yearFilter.innerHTML = '<option value="">Todos los años</option>' + 
      years.map(y => `<option value="${y}">${y}</option>`).join('');

    // Extract unique genres
    const genres = [...new Set(movies.map(m => m.genres || []).flat().filter(Boolean))].sort();
    genreFilter.innerHTML = '<option value="">Todos los géneros</option>' + 
      genres.map(g => `<option value="${g}">${g}</option>`).join('');
  };

  // Main Filtering and Sorting Logic
  const applyFiltersAndSort = () => {
    const searchQuery = searchBar.value.toLowerCase().trim();
    const selectedCategory = categoryFilter.value;
    const selectedSubCategory = subCategoryFilter.value;
    const selectedYear = yearFilter.value;
    const selectedGenre = genreFilter.value;
    const activeSort = orderFilter.value;

    // Apply filtering
    filteredMovies = movies.filter(m => {
      // Search matches title, originalTitle, director, cast, folderPath or overview
      const searchStr = `${m.title} ${m.originalTitle} ${m.director} ${m.cast.join(' ')} ${m.folderPath} ${m.overview}`.toLowerCase();
      const matchesSearch = !searchQuery || searchStr.includes(searchQuery);

      // Category matching
      const matchesCategory = !selectedCategory || m.category === selectedCategory;

      // Subcategory matching
      const matchesSubCategory = !selectedSubCategory || m.subCategory === selectedSubCategory;

      // Year matching
      const matchesYear = !selectedYear || m.year === parseInt(selectedYear);

      // Genre matching
      const matchesGenre = !selectedGenre || (m.genres && m.genres.includes(selectedGenre));

      return matchesSearch && matchesCategory && matchesSubCategory && matchesYear && matchesGenre;
    });

    // Apply sorting
    filteredMovies.sort((a, b) => {
      if (activeSort === 'title-asc') {
        return a.title.localeCompare(b.title, 'es', { sensitivity: 'base' });
      } else if (activeSort === 'title-desc') {
        return b.title.localeCompare(a.title, 'es', { sensitivity: 'base' });
      } else if (activeSort === 'year-desc') {
        return b.year - a.year;
      } else if (activeSort === 'year-asc') {
        return a.year - b.year;
      } else if (activeSort === 'rating-desc') {
        // Parse rating values like "8.5/10" or handle "Desconocida"
        const getRatingVal = (str) => {
          if (!str || str === 'Desconocida') return -1;
          const num = parseFloat(str);
          return isNaN(num) ? -1 : num;
        };
        return getRatingVal(b.rating) - getRatingVal(a.rating);
      }
      return 0;
    });

    // Render results
    renderGrid();
    updateCountDisplay();
  };

  // Update count indicator
  const updateCountDisplay = () => {
    const totalCount = movies.length;
    const filteredCount = filteredMovies.length;
    if (filteredCount === totalCount) {
      moviesCount.textContent = `Mostrando todas las ${totalCount} películas`;
    } else {
      moviesCount.textContent = `Mostrando ${filteredCount} de ${totalCount} películas filtradas`;
    }
  };

  // Reset all filters in one click
  const resetAllFilters = () => {
    searchBar.value = '';
    categoryFilter.value = '';
    subCategoryFilter.value = '';
    yearFilter.value = '';
    genreFilter.value = '';
    orderFilter.value = 'title-asc';
    applyFiltersAndSort();
  };

  // Helper to create directory tree path representation
  const formatDirectoryPath = (folder) => {
    if (!folder) return `<span class="dir-node">DVDs</span>`;
    const parts = ["DVDs", ...folder.split(/[/\\]+/).filter(Boolean)];
    return parts
      .map(p => `<span class="dir-node">${p}</span>`)
      .join('<span class="dir-sep"> &gt; </span>');
  };

  // Render cards in main grid
  const renderGrid = () => {
    root.innerHTML = '';
    
    if (filteredMovies.length === 0) {
      const emptyState = document.createElement('div');
      emptyState.className = 'empty-state-card';
      emptyState.style.gridColumn = '1 / -1';
      emptyState.style.padding = '3rem';
      emptyState.style.textAlign = 'center';
      emptyState.style.background = 'var(--glass-bg)';
      emptyState.style.borderRadius = '20px';
      emptyState.style.border = '1px solid var(--glass-border)';
      emptyState.style.backdropFilter = 'blur(10px)';
      emptyState.innerHTML = `
        <h3 style="margin-bottom: 0.5rem; color: var(--color-glow);">Ninguna película coincide con tus filtros</h3>
        <p style="color: var(--text-dim);">Prueba a escribir otro término o a restablecer los filtros para volver a ver la lista.</p>
      `;
      root.appendChild(emptyState);
      return;
    }

    const grid = document.createElement('div');
    grid.className = 'main-grid';

    filteredMovies.forEach((movie, index) => {
      const card = document.createElement('div');
      card.className = 'movie-card';
      
      // Glass card poster content
      const posterWrapper = document.createElement('div');
      posterWrapper.className = 'poster-wrapper';
      
      const img = document.createElement('img');
      img.className = 'movie-poster';
      img.src = movie.poster;
      img.alt = movie.title;
      img.loading = 'lazy'; // Improve performance
      
      // DVD spinning disc indicator
      const disc = document.createElement('div');
      disc.className = 'disc-overlay';

      posterWrapper.appendChild(img);
      posterWrapper.appendChild(disc);
      card.appendChild(posterWrapper);

      // Card metadata details at bottom
      const info = document.createElement('div');
      info.className = 'movie-info';

      const titleEl = document.createElement('h3');
      titleEl.className = 'movie-title';
      titleEl.textContent = movie.title;
      titleEl.title = movie.title;

      const metaBottom = document.createElement('div');
      metaBottom.className = 'card-meta-bottom';

      const yearEl = document.createElement('span');
      yearEl.className = 'card-year';
      yearEl.textContent = movie.year;

      const ratingEl = document.createElement('span');
      ratingEl.className = 'card-rating';
      
      // Display small stars if rating is valid
      const ratingNum = parseFloat(movie.rating);
      if (!isNaN(ratingNum)) {
        ratingEl.innerHTML = `★ ${ratingNum.toFixed(1)}`;
      } else {
        ratingEl.innerHTML = `🎬 ${movie.category}`;
      }

      metaBottom.appendChild(yearEl);
      metaBottom.appendChild(ratingEl);
      info.appendChild(titleEl);
      info.appendChild(metaBottom);
      card.appendChild(info);

      // Open popup on click
      card.addEventListener('click', () => {
        openModal(index);
      });

      grid.appendChild(card);
    });

    root.appendChild(grid);
  };

  // Modal / Popup actions
  const openModal = (index) => {
    if (index < 0 || index >= filteredMovies.length) return;
    
    currentMovieIndex = index;
    const movie = filteredMovies[currentMovieIndex];

    // Ensure mobile filters close when opening a movie
    if (controlsContainer) {
      controlsContainer.classList.remove('active');
      document.body.classList.remove('mobile-filters-open');
    }

    // Set active class on overlay to show popup
    modalOverlay.classList.add('active');
    document.body.style.overflow = 'hidden'; // Disable background scroll

    // Build popup content HTML
    modalContent.innerHTML = '';

    // Backdrop blurry image
    

    // Detail layout grid
    const detailGrid = document.createElement('div');
    detailGrid.className = 'movie-detail-container';

        // Left Column: Poster + Button wrapper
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

    detailGrid.appendChild(leftCol);

    // Right Column: Details
    const infoCol = document.createElement('div');
    infoCol.className = 'detail-info';

    // Title area
    const titleArea = document.createElement('div');
    titleArea.className = 'detail-title-area';
    
    const h2 = document.createElement('h2');
    h2.className = 'detail-title';
    h2.textContent = movie.title;
    titleArea.appendChild(h2);

    if (movie.originalTitle && movie.originalTitle !== movie.title) {
      const origTitle = document.createElement('span');
      origTitle.className = 'detail-original-title';
      origTitle.textContent = `Título original: ${movie.originalTitle}`;
      titleArea.appendChild(origTitle);
    }
    infoCol.appendChild(titleArea);

    // Dynamic pills (Year, Runtime, Rating)
    const pills = document.createElement('div');
    pills.className = 'detail-meta-pills';

    const pillYear = document.createElement('span');
    pillYear.className = 'detail-pill';
    pillYear.textContent = `Año: ${movie.year}`;
    pills.appendChild(pillYear);

    const pillRuntime = document.createElement('span');
    pillRuntime.className = 'detail-pill';
    pillRuntime.textContent = `Duración: ${movie.runtime}`;
    pills.appendChild(pillRuntime);

    if (movie.rating && movie.rating !== 'Desconocida') {
      const pillRating = document.createElement('span');
      pillRating.className = 'detail-pill rating-pill';
      pillRating.textContent = `Nota TMDB: ${movie.rating}`;
      pills.appendChild(pillRating);
    }
    infoCol.appendChild(pills);

    // Metadata details list
    const metaGrid = document.createElement('div');
    metaGrid.className = 'detail-metadata-grid';

    // 1. DIRECTOR
    metaGrid.appendChild(createMetaItem('Director', movie.director));

    // 2. PRODUCTORA
    metaGrid.appendChild(createMetaItem('Productora', movie.productora));

    // 2.5 NACIONALIDAD
    if (movie.nationality) {
      const flagCodeMap = {
        'Estados Unidos': 'us',
        'Reino Unido': 'gb',
        'España': 'es',
        'Francia': 'fr',
        'Japón': 'jp',
        'Corea del Sur': 'kr',
        'Alemania': 'de',
        'Italia': 'it',
        'Canadá': 'ca',
        'Australia': 'au',
        'México': 'mx',
        'India': 'in'
      };
      const code = flagCodeMap[movie.nationality];
      
      if (code) {
        const container = document.createElement('span');
        container.style.display = 'flex';
        container.style.alignItems = 'center';
        container.style.gap = '6px';
        container.innerHTML = `<img src="https://flagcdn.com/w20/${code}.png" srcset="https://flagcdn.com/w40/${code}.png 2x" width="20" alt="${movie.nationality}" style="border-radius: 2px;"> <span>${movie.nationality}</span>`;
        metaGrid.appendChild(createMetaItem('Nacionalidad', container));
      } else {
        metaGrid.appendChild(createMetaItem('Nacionalidad', movie.nationality));
      }
    }

    // 3. CATEGORÍAS (3 categories)
    const genresContainer = document.createElement('div');
    genresContainer.className = 'genres-list';
    movie.genres.forEach(g => {
      const badge = document.createElement('span');
      badge.className = 'genre-badge';
      badge.textContent = g;
      genresContainer.appendChild(badge);
    });
    metaGrid.appendChild(createMetaItem('Categorías', genresContainer));

    // 4. REPARTO
    const castString = movie.cast.length > 0 ? movie.cast.join(', ') : 'No disponible';
    metaGrid.appendChild(createMetaItem('Reparto principal', castString));

    // 5. RUTA / ÁRBOL DE DIRECTORIO DE LA LISTA
    const treePath = document.createElement('div');
    treePath.className = 'directory-path';
    treePath.innerHTML = formatDirectoryPath(movie.folderPath);
    metaGrid.appendChild(createMetaItem('Ubicación física', treePath));

    infoCol.appendChild(metaGrid);

    // 6. SINOPSIS
    const synopsisSection = document.createElement('div');
    synopsisSection.className = 'detail-synopsis';
    
    const synHeading = document.createElement('h3');
    synHeading.textContent = 'Sinopsis';
    
    const synText = document.createElement('p');
    synText.textContent = movie.overview;

    synopsisSection.appendChild(synHeading);
    synopsisSection.appendChild(synText);
    infoCol.appendChild(synopsisSection);

    

    // 7. Spinning DVD disc element for background decoration
    const spinningDisc = document.createElement('div');
    spinningDisc.className = 'spinning-dvd-detail';
    infoCol.appendChild(spinningDisc);

    detailGrid.appendChild(infoCol);
    modalContent.appendChild(detailGrid);

    // Update popup arrows visibility based on indices
    updateModalArrows();
  };

  // Helper function to build metadata elements easily
  const createMetaItem = (label, value) => {
    const item = document.createElement('div');
    item.className = 'meta-item';
    
    const labelSpan = document.createElement('span');
    labelSpan.className = 'meta-label';
    labelSpan.textContent = label;
    item.appendChild(labelSpan);

    const valueSpan = document.createElement('span');
    valueSpan.className = 'meta-value';
    
    if (value instanceof HTMLElement) {
      valueSpan.appendChild(value);
    } else {
      valueSpan.textContent = value;
    }
    
    item.appendChild(valueSpan);
    return item;
  };

  // Close modal popup
  const closeModal = () => {
    modalOverlay.classList.remove('active');
    document.body.style.overflow = ''; // Enable background scroll
    currentMovieIndex = -1;
  };

  // Navigate next/prev movies directly within popup
  const navigateModal = (direction) => {
    if (filteredMovies.length === 0) return;
    
    let newIndex = currentMovieIndex + direction;
    
    // Wrap around cyclic navigation (extremely fluid)
    if (newIndex < 0) {
      newIndex = filteredMovies.length - 1;
    } else if (newIndex >= filteredMovies.length) {
      newIndex = 0;
    }

    openModal(newIndex);
  };

  // Show or hide arrows depending on movie count
  const updateModalArrows = () => {
    if (filteredMovies.length <= 1) {
      modalNavPrev.style.display = 'none';
      modalNavNext.style.display = 'none';
    } else {
      modalNavPrev.style.display = 'flex';
      modalNavNext.style.display = 'flex';
    }
  };

  // Wait for movies database to be loaded
  const checkDatabaseAndStart = () => {
    if (window.movieData && window.movieData.length > 0) {
      init();
    } else {
      // Retry in 100ms in case data loads dynamically or asynchronously
      setTimeout(checkDatabaseAndStart, 100);
    }
  };

  checkDatabaseAndStart();
});
