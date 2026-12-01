# social-media-assets

Public images for Princess Bube's social posts (TikTok carousels scheduled through Buffer).
Served by GitHub Pages so Buffer can download each slide from a direct https URL:

    https://princesso.github.io/social-media-assets/tiktok/<carousel-id>/<NN>.jpg

- `carousels.json`: slide text and captions for each carousel
- `tools/make_carousel.py`: renders 1080x1920 JPG slides (Poppins, OFL font; no third-party images)
- `tiktok/<carousel-id>/`: rendered slides

Regenerate: `python3 tools/make_carousel.py [carousel-id]`
