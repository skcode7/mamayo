import tailwindcss from '@tailwindcss/vite';
import { withPwa } from '@vite-pwa/sveltekit';
import { defineConfig } from 'vite';

import svelteConfig from './svelte.config.js';

const { kit, ...svelteOptions } = svelteConfig;
const sveltekitOptions = { ...svelteOptions, ...kit };
const buildRevision = String(Date.now());

export default defineConfig({
  plugins: [
    tailwindcss(),
    withPwa(
      sveltekitOptions,
      {
        strategies: 'generateSW',
        registerType: 'autoUpdate',
        injectRegister: false,
        additionalManifestEntries: [
          {
            url: '_app/env.js',
            revision: buildRevision
          },
          {
            url: '_app/version.json',
            revision: buildRevision
          },
          {
            url: 'uicons/uicons.woff2',
            revision: buildRevision
          }
        ],
        kit: {
          spa: true,
          adapterFallback: 'index.html'
        },
        manifest: {
          name: 'Mamayo',
          short_name: 'Mamayo',
          description: 'Plataforma personal de entrenamiento',
          lang: 'es',
          theme_color: '#0f172a',
          background_color: '#fafaf9',
          display: 'standalone',
          start_url: '/',
          icons: [
            {
              src: '/brand/zancada/zancada-claro-192.png',
              sizes: '192x192',
              type: 'image/png'
            },
            {
              src: '/brand/zancada/zancada-claro-512.png',
              sizes: '512x512',
              type: 'image/png'
            },
            {
              src: '/brand/zancada/zancada-maskable-claro-512.png',
              sizes: '512x512',
              type: 'image/png',
              purpose: 'maskable'
            }
          ]
        },
        generateSW: {
          globStrict: false,
          navigateFallback: '/index.html'
        },
        devOptions: {
          enabled: false
        }
      }
    )
  ]
});
