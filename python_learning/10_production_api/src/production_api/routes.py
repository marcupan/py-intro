"""FastAPI CRUD routes with Redis caching and SQLAlchemy persistence."""
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from production_api.cache import cache_delete, cache_get, cache_set
from production_api.config import settings
from production_api.database import get_session, init_db
from production_api.repository import PostRepository
from production_api.schemas import PostCreate, PostResponse, PostUpdate, PostsPage


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await init_db()
    yield


app = FastAPI(title=settings.api_title, version=settings.api_version, lifespan=lifespan)

# Cache key helpers
_POST_KEY = "post:{id}"
_LIST_KEY = "posts:list:{skip}:{limit}"


async def get_repo(
        session: AsyncSession = Depends(get_session),
) -> AsyncGenerator[PostRepository, None]:
    yield PostRepository(session)


# ---------------------------------------------------------------------------
# POST /posts — create a new post
# ---------------------------------------------------------------------------


@app.post("/posts", response_model=PostResponse, status_code=201)
async def create_post(
        data: PostCreate,
        repo: PostRepository = Depends(get_repo),
) -> PostResponse:
    """Create a post and invalidate the list cache."""

    post = await repo.create(data)

    await cache_delete(_LIST_KEY.format(skip=0, limit=20))

    return PostResponse.model_validate(post)


# ---------------------------------------------------------------------------
# GET /posts/{post_id} — fetch single post (cache-first)
# ---------------------------------------------------------------------------


@app.get("/posts/{post_id}", response_model=PostResponse)
async def get_post(
        post_id: int,
        repo: PostRepository = Depends(get_repo),
) -> PostResponse:
    """Return a post from cache if available, otherwise load from DB and cache it."""

    key = _POST_KEY.format(id=post_id)

    cached = await cache_get(key)
    if cached:
        return PostResponse(**cached)

    post = await repo.get(post_id)
    if post is None:
        raise HTTPException(404, "Post not found")

    response = PostResponse.model_validate(post)

    await cache_set(key, response.model_dump(mode="json"))

    return response


# ---------------------------------------------------------------------------
# GET /posts — list posts with pagination
# ---------------------------------------------------------------------------


@app.get("/posts", response_model=PostsPage)
async def list_posts(
        skip: int = Query(default=0, ge=0),
        limit: int = Query(default=20, ge=1, le=100),
        repo: PostRepository = Depends(get_repo),
) -> PostsPage:
    """List posts with optional cache."""

    key = _LIST_KEY.format(skip=skip, limit=limit)

    cached = await cache_get(key)
    if cached:
        return PostsPage(**cached)

    posts, total = await repo.list_posts(skip=skip, limit=limit)
    page = PostsPage(
        items=[PostResponse.model_validate(p) for p in posts],
        total=total,
        skip=skip,
        limit=limit,
    )

    await cache_set(key, page.model_dump(mode="json"))

    return page


# ---------------------------------------------------------------------------
# PUT /posts/{post_id} — full or partial update
# ---------------------------------------------------------------------------


@app.put("/posts/{post_id}", response_model=PostResponse)
async def update_post(
        post_id: int,
        data: PostUpdate,
        repo: PostRepository = Depends(get_repo),
) -> PostResponse:
    """Update a post and invalidate its cache entry."""

    post = await repo.update(post_id, data)
    if post is None:
        raise HTTPException(404, "Post not found")

    response = PostResponse.model_validate(post)

    key = _POST_KEY.format(id=post_id)

    await cache_delete(key)
    await cache_delete(_LIST_KEY.format(skip=0, limit=20))

    return response


# ---------------------------------------------------------------------------
# DELETE /posts/{post_id}
# ---------------------------------------------------------------------------


@app.delete("/posts/{post_id}", status_code=204)
async def delete_post(
        post_id: int,
        repo: PostRepository = Depends(get_repo),
) -> None:
    """Delete a post and invalidate all related cache entries."""

    deleted = await repo.delete(post_id)

    if not deleted:
        raise HTTPException(404, "Post not found")

    await cache_delete(_POST_KEY.format(id=post_id))
    await cache_delete(_LIST_KEY.format(skip=0, limit=20))
