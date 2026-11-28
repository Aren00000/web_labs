import logging

from app.repositories.post_repository import PostRepository
from app.schemas import PostCreate

logger = logging.getLogger('lab7')


class PostService:
    def __init__(self, repo: PostRepository):
        self.repo = repo

    async def create(self, user_id: int, data: PostCreate):
        try:
            post = await self.repo.create(user_id, data.title)
            await self.repo.session.commit()
            return post
        except Exception:
            await self.repo.session.rollback()
            raise

    async def list_posts(self, optimized: bool):
        connection = await self.repo.session.connection()
        info = connection.sync_connection.info
        info['query_log'] = []
        try:
            if optimized:
                items = await self.repo.get_all_with_authors()
            else:
                items = await self.repo.get_all_n_plus_one()
            return {'query_count': len(info['query_log']), 'items': items}
        finally:
            info.pop('query_log', None)
