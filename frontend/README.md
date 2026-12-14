# Frontend · La Estación 365

Angular y los recursos de la carta y el panel administrativo.

- `src/`: pantallas, servicios y estilos.
- `public/`: recursos que se sirven en la web.
- `recursos/`: imágenes originales, QR y video; no forman parte del sitio compilado.
- `scripts/`: exportación del catálogo local y generación del SQL inicial de Neon.
- `dist/`, `.angular/` y `node_modules/`: archivos generados, excluidos de Git.

Desde la raíz del repositorio puedes seguir usando `npm install`, `npm start`, `npm run build` y `npm test -- --watch=false --browsers=ChromeHeadless`.

Desde esta carpeta también funcionan `npm ci`, `npm start`, `npm run build` y `npm test -- --watch=false --browsers=ChromeHeadless`. `npm start` prepara la API local antes de iniciar Angular. `npm run dev` inicia únicamente Angular, para cuando la API ya está lista.

La compilación queda en `dist/sabor-a-mar/browser/`. La API local usa el puerto 8001 y Angular el 4201, según `proxy.conf.json` y `angular.json`.

La base visual del panel administrativo y las reglas para mantenerla están en [src/styles/operations/README.md](src/styles/operations/README.md).

Las pantallas administrativas están agrupadas por área en `src/app/features/operations/`. Consulta su [guía de organización](src/app/features/operations/README.md) para ubicar navegación, sesión, Salón, Cocina, Caja, Inventario y Configuración.
