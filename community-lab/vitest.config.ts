import { defineConfig } from "vitest/config";

// PGlite compiles Postgres to WebAssembly on first start, which can take longer than Vitest's 10 s default
// hook timeout on a busy or slow machine. The schema tests are correct; they just start slowly.
export default defineConfig({
  test: { hookTimeout: 90_000, testTimeout: 30_000 },
});
