from redis.asyncio import Redis


class TokenRedisRepository:
    def __init__(self, redis: Redis):
        self.redis = redis

    @staticmethod
    def _get_key(token_hash: str) -> str:
        return f"refresh:{token_hash}"

    async def save_token(self, user_id: int, token_hash: str, ttl: int) -> None:
        key = self._get_key(token_hash)
        await self.redis.setex(name=key, time=ttl, value=str(user_id))

    async def get_user_id_by_token_hash(self, token_hash: str) -> int | None:
        key = self._get_key(token_hash)
        user_id = await self.redis.get(key)
        if user_id:
            return int(user_id)
        return None

    async def delete_token(self, token_hash: str) -> None:
        key = self._get_key(token_hash)
        await self.redis.delete(key)