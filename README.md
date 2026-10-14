# EucaNutri Dashboard integration — starter

This is a **starter template** for a single private GitHub repository, not validated project data.

- `dashboard/`: static Cloudflare Pages output, including the original interface with four new live indicator cards.
- `image_dataset/metadata.csv`: **fictional sample data**. Replace with reviewed metadata before claiming real progress.
- `scripts/generate_indicators.py`: standard-library-only Python build script. Fails on missing/invalid metadata.
- Other folders contain placeholder README files for later work.

Cloudflare Pages build settings (for Git-connected Pages projects):
- Root directory: repository root (default)
- Build command: `python3 scripts/generate_indicators.py`
- Build output directory: `dashboard`
- Production branch: `main` (if your primary branch is named `main`)

## Local test

From repository root:

```sh
python3 scripts/generate_indicators.py
python3 -m http.server 8000 --directory dashboard
```

Open http://localhost:8000; verify the indicator cards show 5, 2, 3, 3.

## Privacy and accuracy

Do not add plot coordinates, personal data, tokens, confidential lab records or image files to `dashboard/`. Only publish approved aggregates. Ensure Cloudflare Access protects production and preview URLs. A private GitHub repository does not make the Pages website private. Avoid checking demo values into a real report without explicitly labelling them demonstrative.

If you already have an established dashboard/ directory, merge carefully instead of overwriting files.
