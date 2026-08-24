# Professional polish checkpoint

Changes in this checkpoint:
- responsive typography and minimum readable text sizes
- fixed `F =` expression prefix wrapping/distortion
- cleaner layered circuit layout with barycentric ordering
- orthogonal rounded wiring and larger gate labels
- Gemini response formatting (headings, bullets, bold, code) and removal of raw `$` math delimiters
- Gemini prompt asks for readable non-LaTeX output
- `.env` loading fixed in backend configuration
- Gemini REST client updated to the working header-based API-key request
- default local model set to `gemini-3.6-flash`
- local/LAN frontend uses Vite `/api` proxy, so friends on the same Wi-Fi can access the app without pointing their browser at `127.0.0.1`
- `start-lan.bat` and LAN hosting instructions added
