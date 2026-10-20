# Adding event photos

The gallery is generated from folders of photos. You do not edit HTML or type a list of filenames.

## First-time setup

Install Python 3.11 or later, then from this repository run:

```powershell
python -m pip install -r requirements.txt
```

On this computer, the bundled Python executable is:

```text
C:\Users\jben_\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe
```

Use `& 'that full path'` instead of `python` in PowerShell if Python is not on PATH.

## Add or replace photos

1. Copy photos into `gallery-source/2026/`. This folder is ignored by Git and excluded from the public package. Keep a backup of the original ZIP separately.
2. Run:

```powershell
python scripts/gallery_import.py --year 2026
python scripts/build_site.py --package
```

The precise existing source folder on this computer is:

```text
C:\Users\jben_\Documents\Codex\2026-05-06\github-plugin-github-openai-curated-help\clearwheezin-dev\gallery-source\2026
```

All 90 supplied 2026 photos have already been imported. The ten existing photos remain under 2025.

For another year, copy photos into `gallery-source/2027/` and use `--year 2027`. New nonempty years appear automatically, newest first. No HTML changes are needed.

The importer accepts JPG/JPEG, PNG and WebP, including mixed-case extensions and nested folders. Export HEIC/HEIF photos to JPEG using your phone's photo export or a desktop photo editor before importing. HEIC/HEIF is deliberately rejected with a clear message rather than silently skipped.

It corrects EXIF orientation, strips metadata including GPS from generated images, avoids upscaling, and makes WebP thumbnails up to 600 pixels on the longest edge plus lightbox images up to 1920 pixels. The grid loads thumbnails in batches of 24; large images load only when opened. Originals are never modified or removed.

## Credits, captions and descriptions

Edit `gallery-metadata/2026.json`. Keep `defaultPhotographer` as `null` unless the author of every image is confirmed. Add Holly Louwerse only to photos confirmed as hers. Filename initials alone were not treated as confirmation.

Example configuration (replace the illustrative filename):

```json
{
  "defaultPhotographer": null,
  "images": {
    "actual-photo.jpg": {
      "photographer": "Holly Louwerse",
      "caption": "Your caption",
      "alt": "A brief description of what the photograph shows"
    }
  }
}
```

Keys can be relative source filenames or stable photo IDs from `gallery-manifests/2026.json`. IDs survive renames. Per-photo metadata overrides the default; previous credits survive subsequent imports. Use an explicit `null` to remove an incorrect credit. Re-run the import after editing metadata.

New photos have a neutral event-photo description until a more specific alt description is provided; no subjects or scenes are invented.

## Remove, rename, or regenerate

- To remove a photo, move it outside the source folder and re-run the import. Only the matching generated images and manifest entry are removed. Keep your original separately.
- Renaming an unchanged photo preserves its stable ID and metadata. Exact byte-for-byte duplicates appear once.
- To replace a photo, replace its source file and import again. Changed bytes generate a new ID. Set metadata for the replacement if needed.
- To regenerate everything: `python scripts/gallery_import.py --year 2026 --force`.
- Re-running with unchanged files skips image generation and does not add duplicates.
- A corrupt supported image aborts processing before the existing manifest is replaced. Fix or move the faulty file and retry.

## Commit and publish

Commit `assets/gallery/YYYY/thumbnails/`, `assets/gallery/YYYY/large/`, all `gallery-manifests/`, and edited `gallery-metadata/` files. Also commit importer, templates and documentation changes when applicable. Never force-add `gallery-source/` or `_site/`.

Run `python scripts/build_site.py --package` and preview `_site` over HTTP:

```powershell
python -m http.server 8765 --directory _site
```

Open `http://localhost:8765/gallery.html`. Double-clicking an HTML file does not provide the HTTP access needed to load manifests.

Publication is a separate step requiring the owner's approval. Verify GitHub Settings → Pages for the publishing branch/folder or Actions workflow first. The `_site` folder contains only public assets; no originals or importer source folders are included. See `MAINTENANCE.md`.
