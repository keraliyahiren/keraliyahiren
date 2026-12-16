# Local setup

1. Install Node.js 22 or newer.
2. Run `npm install` to resolve the exact top-level dependency versions and refresh `package-lock.json`.
3. Run `npm run build` to fetch the public profile data (when `GITHUB_TOKEN` is set) and render all SVG cards plus `README.md`.
4. Run `npm run preview` and open `http://localhost:4173/`.

Edit only `profile/config.json` for profile content. To use a personal portrait, add an image inside the repository and set `photo` to its repository-relative path. The renderer uses `sharp` to crop and sample it into a 40×40 square mosaic.

To embed a JetBrains Mono subset, provide your licensed `JetBrainsMono-Regular.otf` at `assets/JetBrainsMono-Regular.otf`. The renderer uses `subset-font` to include only glyphs used by the cards. Without that optional asset, the SVGs use a local/system monospace fallback.

The first GitHub Actions run uses `npm install` to resolve and write the full lockfile from the exact direct dependency pins in `package.json`. The workflow uses the built-in `GITHUB_TOKEN` and commits only generated profile outputs and the lockfile when changed.
