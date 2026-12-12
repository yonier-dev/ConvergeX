import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';

const rootDir = dirname(fileURLToPath(import.meta.url));

export default defineConfig({
  build: {
    rollupOptions: {
      input: {
        errors: resolve(rootDir, 'error-analysis.html'),
        main: resolve(rootDir, 'index.html'),
        newtonRaphson: resolve(rootDir, 'newton-raphson.html'),
        secant: resolve(rootDir, 'secante.html'),
        taylor: resolve(rootDir, 'taylor.html'),
        lagrange: resolve(rootDir, 'lagrange.html'),
        interpolation: resolve(rootDir, 'interpolation.html'),
        curveFitting: resolve(rootDir, 'curve-fitting.html'),
      },
    },
  },
  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': 'http://127.0.0.1:8000',
    },
  },
});
