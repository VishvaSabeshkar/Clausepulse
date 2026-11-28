import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // One origin (localhost:3000) for UI + API, so auth cookies stay
  // SameSite=Strict and no CORS is needed.
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: "http://127.0.0.1:8000/api/:path*",
      },
    ];
  },
};

export default nextConfig;
