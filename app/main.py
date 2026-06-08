from fastapi import FastAPI, HTTPException, Query

from app import firefox_places


app = FastAPI(
    title="Firefox Places API",
    description="A small teaching API around an older Firefox places.sqlite bookmarks database.",
)


@app.get("/health")
def health() -> dict:
    return firefox_places.health()


@app.get("/tags")
def list_tags() -> list[str]:
    return firefox_places.list_tags()


@app.get("/folders/{folder_id}/items")
def list_folder_items(folder_id: int) -> list[dict]:
    return firefox_places.list_folder_items(folder_id)


@app.get("/folders/{folder_id}/last-modified")
def get_folder_last_modified(folder_id: int) -> dict:
    return firefox_places.get_folder_last_modified(folder_id)


@app.get("/bookmarks/{bookmark_id}")
def get_bookmark(bookmark_id: int) -> dict:
    bookmark = firefox_places.get_bookmark(bookmark_id)
    if bookmark is None:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    return bookmark


@app.get("/bookmarks/{bookmark_id}/tags")
def get_bookmark_tags(bookmark_id: int) -> list[str]:
    return firefox_places.get_bookmark_tags(bookmark_id)


@app.get("/bookmarks/{bookmark_id}/description")
def get_description(bookmark_id: int) -> dict:
    return {"bookmark_id": bookmark_id, "description": firefox_places.get_description(bookmark_id)}


@app.get("/search")
def search_bookmarks(
    q: str = Query(min_length=1),
    limit: int = Query(default=25, ge=1, le=100),
) -> list[dict]:
    return firefox_places.search_bookmarks(q=q, limit=limit)

