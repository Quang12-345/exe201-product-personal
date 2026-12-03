from datetime import datetime
from typing import Any

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import Notification


async def create_notification(
    session: AsyncSession,
    *,
    recipient_id: str,
    notification_type: str,
    title: str,
    message: str,
    action_url: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> Notification:
    item = Notification(
        recipient_id=recipient_id,
        type=notification_type,
        title=title,
        message=message,
        action_url=action_url,
        metadata_json=metadata or {},
    )
    session.add(item)
    await session.flush()
    return item


async def list_notifications(
    session: AsyncSession,
    *,
    recipient_id: str,
    limit: int = 30,
) -> list[Notification]:
    now = datetime.utcnow()
    result = await session.execute(
        select(Notification)
        .where(
            Notification.recipient_id == recipient_id,
            (Notification.expires_at.is_(None)) | (Notification.expires_at > now),
        )
        .order_by(Notification.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


async def count_unread(session: AsyncSession, recipient_id: str) -> int:
    now = datetime.utcnow()
    result = await session.execute(
        select(func.count(Notification.id)).where(
            Notification.recipient_id == recipient_id,
            Notification.is_read.is_(False),
            (Notification.expires_at.is_(None)) | (Notification.expires_at > now),
        )
    )
    return int(result.scalar_one() or 0)


async def get_notification(
    session: AsyncSession,
    *,
    notification_id: str,
    recipient_id: str,
) -> Notification | None:
    result = await session.execute(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.recipient_id == recipient_id,
        )
    )
    return result.scalar_one_or_none()


async def mark_read(session: AsyncSession, item: Notification) -> Notification:
    if not item.is_read:
        item.is_read = True
        item.read_at = datetime.utcnow()
        await session.flush()
    return item


async def mark_all_read(session: AsyncSession, recipient_id: str) -> int:
    now = datetime.utcnow()
    result = await session.execute(
        update(Notification)
        .where(
            Notification.recipient_id == recipient_id,
            Notification.is_read.is_(False),
        )
        .values(is_read=True, read_at=now)
    )
    await session.flush()
    return int(result.rowcount or 0)


async def delete_notification(
    session: AsyncSession,
    *,
    notification_id: str,
    recipient_id: str,
) -> bool:
    item = await get_notification(
        session,
        notification_id=notification_id,
        recipient_id=recipient_id,
    )
    if item is None:
        return False
    await session.delete(item)
    await session.flush()
    return True


async def delete_read_notifications(session: AsyncSession, recipient_id: str) -> int:
    from sqlalchemy import delete

    result = await session.execute(
        delete(Notification).where(
            Notification.recipient_id == recipient_id,
            Notification.is_read.is_(True),
        )
    )
    await session.flush()
    return int(result.rowcount or 0)
