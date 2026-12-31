# Maintaining Clearwheezin

The site remains plain static HTML, CSS and browser JavaScript. Python renders editable templates and imports photos; there is no server application, database or CMS. Pillow is the only image-processing dependency.

## Annual event updates

1. Edit `event-config.json`: year, ISO dates, Friday-to-Sunday weekend label, race descriptions, start/final-lap times, and schedule entries. Schedule labels and individual times are explicit so planning details can be changed independently. Keep startTime/finalLapTime and schedule entries consistent.
2. Edit `templates/*.html` only when changing page copy or structure. Generated top-level HTML is overwritten by the build.
3. Run `python scripts/build_site.py --package`.
4. Preview and test before publication. Historical pages live in `archive/2026/`; do not apply global year replacements to archives or gallery data. The gallery retains 2025 and 2026 groupings.

The 2027 dates and simultaneous 11 AM Saturday starts are confirmed. Other schedule times are planning details. Sunday's 12:30 PM awards and community BBQ are proposed. Family activities and entertainment mentioned on Sponsors are possible future improvements, not confirmed activities.

## Registration

Edit these fields in `event-config.json`, then rebuild:

- `registrationStatus: "coming-soon"` displays `registrationOpeningMessage` (currently **Registration Opens in January 2027**).
- `registrationStatus: "open"` requires an explicit HTTPS `registrationURL`; the build rejects an empty/invalid URL.
- `registrationStatus: "closed"` displays **Registration Closed**.

Status never changes automatically with the date. When registration is open, navigation and footer registration links lead directly to the configured registration URL. Otherwise they lead to `index.html#registration`. Old forms are retained only within the clearly labelled historical 2026 archive.

## Sponsors

Add records to the `sponsors` array in `sponsors-data.json`. For example (illustrative only):

```json
{
  "sponsors": [
    {
      "name": "Actual sponsor name",
      "years": [2027, 2026],
      "logo": "assets/sponsors/actual-sponsor.webp",
      "website": "https://actual-sponsor.example",
      "description": "Approved description",
      "category": null
    }
  ]
}
```

Put approved logo files in `assets/sponsors/` and rebuild. Missing logos fall back to the sponsor's name; website, description and category are optional. HTTPS URLs are validated. Empty years are hidden; newest years appear first. The same sponsor can use a `years` array. No sponsors were fabricated; the initial array is empty. The recruitment email is `info@clearwheezin.ca`.

## Photos

See `GALLERY_README.md` for exact folders, bulk commands, credits, removals, replacement and new-year instructions. Supplied photo originals remain in ignored `gallery-source/2026/` and the user's original ZIP.

## Build, test and deployment

```powershell
python -m pip install -r requirements.txt
python scripts/build_site.py --package
python -m unittest discover -s tests -v
python -m http.server 8765 --directory _site
```

Open localhost in a browser; check all six pages, desktop and mobile, navigation, registration, sponsor contact, gallery Load More, arrow keys, Escape, touch controls and focus return.

Repository: `https://github.com/jbenlouwerse-hub/clearwheezin.git`.
The prior working branch was `dev`; these updates are prepared locally on `update-2027`. The default branch is `main`. README identifies GitHub Pages hosting, and CNAME specifies `www.clearwheezin.ca`. **The actual Pages publishing source has not been verified. Do not assume that pushing dev is safe or that main is the publishing branch.**

Before any production publication, inspect repository Settings → Pages and the deployment workflow; review the diff and obtain the owner's explicit approval. No remote branch was pushed and no production deployment was initiated during this implementation. For branch/root Pages hosting, generated root HTML/assets are committed; for an Actions artifact deployment, `_site` is the public artifact. Configure that workflow only after the publishing settings are known. Do not upload gallery-source, the full working repository, or original full-resolution photos.

Outstanding: confirmed photographer mapping, actual sponsor details/logos, final proposed schedule timing, and verification of hosting source/DNS ownership. These do not prevent local completion or review.
