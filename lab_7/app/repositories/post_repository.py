from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import PostModel, UserModel


class PostRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user_id: int, title: str) -> PostModel:
        post = PostModel(user_id=user_id, title=title)
        self.session.add(post)
        await self.session.flush()
        await self.session.refresh(post)
        return post

    async def get_all_n_plus_one(self) -> list[dict]:
        result = await self.session.execute(select(PostModel))
        posts = result.scalars().all()
        items = []
        for post in posts:
            author_result = await self.session.execute(
                select(UserModel).where(UserModel.id == post.user_id)
            )
            author = author_result.scalar_one()
            items.append(
                {
                    'id': post.id,
                    'title': post.title,
                    'author_name': author.name,
                }
            )
        return items

    async def get_all_with_authors(self) -> list[dict]:
        result = await self.session.execute(
            select(PostModel).options(selectinload(PostModel.author))
        )
        posts = result.scalars().all()
        return [
            {'id': p.id, 'title': p.title, 'author_name': p.author.name}
            for p in posts
        ]
