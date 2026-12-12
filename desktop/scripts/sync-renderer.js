const fs = require("fs");
const path = require("path");

const src = path.resolve(__dirname, "..", "..", "docs", "app");
const dest = path.resolve(__dirname, "..", "renderer");

fs.rmSync(dest, { recursive: true, force: true });
fs.cpSync(src, dest, { recursive: true });
console.log(`Renderer synchronisé : ${src} -> ${dest}`);
