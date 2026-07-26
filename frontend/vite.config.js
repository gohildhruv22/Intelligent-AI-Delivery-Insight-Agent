import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '');
  // Must match backend PORT (default 8002 — see backend/.env.example)
  const apiTarget = env.VITE_API_PROXY_TARGET || 'http://127.0.0.1:8002';
  const apiProxy = {
    '/api': {
      target: apiTarget,
      changeOrigin: true,
    },
  };

  return {
    plugins: [react()],
    server: {
      port: 5173,
      proxy: { ...apiProxy },
    },
    preview: {
      proxy: { ...apiProxy },
    },
  };
});
