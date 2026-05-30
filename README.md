# DVD Library – Frutiger Aero

## Descripción
Esta aplicación muestra una biblioteca de DVDs con un estilo **Frutiger Aero** (gradientes oscuros, efecto glassmorphism y tipografía moderna). Los datos de los DVDs se generan automáticamente en `assets/movies.js` mediante el crawler.

## Instrucciones para ejecutar
1. **Instalar dependencias** (si el proyecto usa Vite/Node):
   ```bash
   npm install
   ```
2. **Iniciar un servidor estático** (ejemplo con Python):
   ```bash
   python -m http.server 8000
   ```
   Luego abre `http://localhost:8000` en el navegador.
3. **Buscar** usando la barra de búsqueda y haz clic en cualquier tarjeta para ver los detalles en un modal.

## Limpieza de archivos obsoletos
Los archivos `assets/index-CySZJ2jo.js` y `assets/index-DHvKIEO-.css` fueron generados por Vite y ya no se utilizan. Puedes eliminarlos con el siguiente comando (PowerShell):
```powershell
Remove-Item -Path "./assets/index-CySZJ2jo.js", "./assets/index-DHvKIEO-.css" -Force
```

---
*Todo el texto está en castellano, tal como solicitaste.*
