"""Database repository for Posts using SQLAlchemy async."""
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from production_api.models import Post
from production_api.schemas import PostCreate, PostUpdate


class PostRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, data: PostCreate) -> Post:
        """Insert a new Post row and return the persisted ORM object."""

        post = Post(
            title=data.title,
            content=data.content,
            tags=data.tags
        )

        self.session.add(post)

        await self.session.commit()
        await self.session.refresh(post)

        return post

    async def get(self, post_id: int) -> Post | None:
        """Fetch a single Post by primary key."""

        result = await self.session.execute(
            select(Post).where(Post.id == post_id)
        )

        return result.scalar_one_or_none()

    async def list_posts(self, skip: int = 0, limit: int = 20) -> tuple[list[Post], int]:
        """
        Return (page_of_posts, total_count).

        Posts are ordered by created_at descending (newest first).
        """

        count_result = await self.session.execute(
            select(func.count()).select_from(Post)
        )
        total = count_result.scalar_one()

        rows = await self.session.execute(
            select(Post).order_by(Post.created_at.desc()).offset(skip).limit(limit)
        )
        posts = list(rows.scalars().all())

        return posts, total

    async def update(self, post_id: int, data: PostUpdate) -> Post | None:
        """Partially update a Post — only fields that are not None are changed."""

        post = await self.get(post_id)
        if post is None:
            return None

        for (field, value) in data.model_dump(exclude_none=True).items():
            setattr(post, field, value)

        post.updated_at = datetime.now(timezone.utc)

        await self.session.commit()
        await self.session.refresh(post)

        return post

    async def delete(self, post_id: int) -> bool:
        """Delete a Post by id."""

        post = await self.get(post_id)
        if post is None:
            return False

        await self.session.delete(post)
        await self.session.commit()

        return True
