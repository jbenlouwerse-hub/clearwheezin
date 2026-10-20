# Clearwheezin website

Static website hosted with GitHub Pages. The 2027 edition is prepared for June 12–13, with 5 km, 10 km and hourly endurance formats.

Edit `event-config.json`, `sponsors-data.json`, and `templates/`, then run:

```powershell
python scripts/build_site.py --package
```

The generated root pages work with branch-based Pages hosting. `_site/` is a public-only package for preview or an artifact deployment. No production publishing source is assumed; verify Settings → Pages before pushing or deploying.

For photos, copy originals into ignored `gallery-source/YYYY/`, then run:

```powershell
python scripts/gallery_import.py --year 2026
```

See **GALLERY_README.md** for photo imports and credits, and **MAINTENANCE.md** for annual updates, registration, sponsors, testing and deployment. Original 2025 photos and a labelled 2026 site archive are preserved. Do not publish without the owner's explicit authorization.
