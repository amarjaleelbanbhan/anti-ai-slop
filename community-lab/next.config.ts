import type { NextConfig } from "next";

// create-next-app enabled cacheComponents and partialPrefetching. This app is per-user (sign-in, a personal
// queue, private forms) with no static shell worth caching, and every page reads the session. Keeping the
// classic dynamic rendering model is simpler and has fewer ways to leak one user's page to another.
const nextConfig: NextConfig = {};

export default nextConfig;
