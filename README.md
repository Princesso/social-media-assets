# social-media-assets

Public images for Princess Bube's social posts (TikTok carousels scheduled through Buffer).
Served by GitHub Pages so Buffer can download each slide from a direct https URL:

    https://princesso.github.io/social-media-assets/tiktok/<carousel-id>/<NN>.jpg

- `carousels.json`: slide text and captions for each carousel
- `tools/make_carousel.py`: renders 1080x1920 JPG slides (Poppins, OFL font; no third-party images)
- `tiktok/<carousel-id>/`: rendered slides

Regenerate: `python3 tools/make_carousel.py [carousel-id]`

## Post images (LinkedIn / X)

Every LinkedIn and X post carries a supporting image, served from:

    https://princesso.github.io/social-media-assets/posts/YYYY-MM-DD-<slug>.png

- `tools/make_post_image.py`: checklist, code and statement cards (1200x675 for X; 1200x1200 or 1200x675 for LinkedIn), PNG under 1 MB. Specs live in `specs/*.json`.
- `tools/screenshot.py`: headless-Chrome screenshot of an allowed public page (official docs, OWASP, ICO, CVE/NVD, GitHub advisories, her own GitHub work or her own tweets), framed with a source label. Crop only; never alter what the page shows. Needs Playwright: `python3 -m venv --system-site-packages ../venv-tools && ../venv-tools/bin/pip install playwright` (uses the system `google-chrome`).
