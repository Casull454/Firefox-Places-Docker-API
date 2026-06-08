# Firefox Places API

This is a small Python/FastAPI project that wraps the useful SQLite queries from the old `WebsiteGenerator` codebase.

The source database is Firefox's `places.sqlite`. This project expects a copy at:

```text
data/places.sqlite
```

## What The Old Code Queried

The old C# code mostly queried:

- `moz_bookmarks` for folder children, titles, bookmark/folder type, and timestamps.
- `moz_bookmarks` with `parent = 4` for tags.
- `moz_places` to connect a bookmark row to a URL.
- `moz_items_annos` for bookmark/folder descriptions.

This API keeps those same ideas but uses parameterized SQL instead of string concatenation.

## Copy The Database

From PowerShell:

```powershell
Copy-Item -LiteralPath 'C:\dev\PD-Data\places.sqlite' -Destination '.\data\places.sqlite' -Force
```

Run that from the `firefox-places-api` directory.

## Run Locally With Python

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:

```text
http://localhost:8000/docs
```

## Build And Run With Docker

```powershell
docker build -t firefox-places-api .
docker run --rm -p 8000:8000 firefox-places-api
```

Then visit:

```text
http://localhost:8000/docs
```

## Endpoints

- `GET /health`
- `GET /tags`
- `GET /folders/{folder_id}/items`
- `GET /folders/{folder_id}/last-modified`
- `GET /bookmarks/{bookmark_id}`
- `GET /bookmarks/{bookmark_id}/tags`
- `GET /bookmarks/{bookmark_id}/description`
- `GET /search?q=term&limit=25`

