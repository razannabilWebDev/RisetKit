import { defineConfig } from "vitest/config";

// Kept separate from vite.config.ts because Vitest 2.x pins its own Vite
// major version; mixing plugin instances produces incompatible Plugin types.
// React JSX is handled by esbuild, which is sufficient for these shell tests.
export default defineConfig({
  esbuild: { jsx: "automatic" },
  test: {
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    globals: true,
    include: ["src/**/*.test.tsx", "src/**/*.test.ts"],
  },
});
