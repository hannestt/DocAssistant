#!/usr/bin/env node
/**
 * amplify-postbuild.js
 * Creates the .amplify-hosting directory structure required by
 * AWS Amplify WEB_COMPUTE for Next.js apps that Amplify can't
 * auto-detect (e.g. Next.js 16+, monorepo setups).
 *
 * Run after `next build` (output: standalone).
 */
const { execSync } = require("child_process");
const fs = require("fs");

const COMPUTE_DIR = ".amplify-hosting/compute/default";
const STATIC_DIR = ".amplify-hosting/static";

// Clean and recreate
fs.rmSync(".amplify-hosting", { recursive: true, force: true });
fs.mkdirSync(COMPUTE_DIR, { recursive: true });
fs.mkdirSync(`${STATIC_DIR}/_next/static`, { recursive: true });

// Standalone server files → compute
execSync(`cp -r .next/standalone/. ${COMPUTE_DIR}`);

// Next.js static chunks → compute (so server.js can find them)
execSync(`cp -r .next/static ${COMPUTE_DIR}/.next/static`);

// Next.js static chunks → static dir (served from CDN)
execSync(`cp -r .next/static/. ${STATIC_DIR}/_next/static`);

// Public assets → static dir
if (fs.existsSync("public")) {
  execSync(`cp -r public/. ${STATIC_DIR}`);
}

// deploy-manifest.json — tells Amplify how to route requests
const manifest = {
  version: 1,
  routes: [
    {
      path: "/_next/static/<*>",
      target: {
        kind: "Static",
        cacheControl: "public, max-age=31536000, immutable",
      },
    },
    {
      path: "/favicon.ico",
      target: { kind: "Static" },
    },
    {
      path: "/<*>",
      target: { kind: "Compute", src: "default" },
    },
  ],
  computeResources: [
    {
      name: "default",
      entrypoint: "server.js",
      runtime: "nodejs20.x",
    },
  ],
  framework: {
    name: "nextjs",
    version: "16.2.3",
  },
};

fs.writeFileSync(
  ".amplify-hosting/deploy-manifest.json",
  JSON.stringify(manifest, null, 2)
);

console.log("✓ .amplify-hosting structure created successfully");
