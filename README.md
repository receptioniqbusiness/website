# Placeholder Studio — Insane Website Creation Company

This starter includes:
- High-energy, animated landing page inspired by leaders like Squarespace, Wix Studio, Webflow, and Base44.
- Color-theory-forward gradients and glassmorphism styling.
- Multi-field quote questionnaire: color preference, page count, budget, description, and image upload.
- Backend “terminal” workflow to review requests and generate a website starter from each quote.
- Google Auth ready UI placeholder (wire-up requires OAuth credentials).

## Run

```bash
python3 server.py
```

Then open `http://localhost:8000`.

## Notes
- Generated site files are written to `data/generated_sites/<quote-id>/index.html`.
- Uploaded images are saved in `data/uploads`.
