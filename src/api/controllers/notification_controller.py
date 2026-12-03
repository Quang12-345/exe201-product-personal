from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import User
from src.models.notification import (
    NotificationItem,
    NotificationListResponse,
    NotificationUnreadCountResponse,
)
from src.repositories import notification_repo


def _to_item(item) -> NotificationItem:
    return NotificationItem(
        id=item.id,
        type=item.type,
        title=item.title,
        message=item.message,
        action_url=item.action_url,
        metadata=item.metadata_json or {},
        is_read=item.is_read,
        read_at=item.read_at,
        created_at=item.created_at,
    )


async def list_notifications_controller(
    session: AsyncSession,
    user: User,
    limit: int,
) -> NotificationListResponse:
    limit = min(max(limit, 1), 50)
    items = await notification_repo.list_notifications(
        session, recipient_id=user.id, limit=limit
    )
    unread_count = await notification_repo.count_unread(session, user.id)
    return NotificationListResponse(
        items=[_to_item(item) for item in items],
        unread_count=unread_count,
    )


async def unread_count_controller(
    session: AsyncSession,
    user: User,
) -> NotificationUnreadCountResponse:
    count = await notification_repo.count_unread(session, user.id)
    return NotificationUnreadCountResponse(unread_count=count)


async def mark_notification_read_controller(
    session: AsyncSession,
    user: User,
    notification_id: str,
) -> NotificationItem:
    item = await notification_repo.get_notification(
        session,
        notification_id=notification_id,
        recipient_id=user.id,
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy thông báo.")
    await notification_repo.mark_read(session, item)
    await session.commit()
    return _to_item(item)


async def mark_all_notifications_read_controller(
    session: AsyncSession,
    user: User,
) -> dict[str, int]:
    count = await notification_repo.mark_all_read(session, user.id)
    await session.commit()
    return {"updated": count}


async def delete_notification_controller(
    session: AsyncSession,
    user: User,
    notification_id: str,
) -> dict[str, bool]:
    deleted = await notification_repo.delete_notification(
        session,
        notification_id=notification_id,
        recipient_id=user.id,
    )
    if not deleted:
        raise HTTPException(status_code=404, detail="Không tìm thấy thông báo.")
    await session.commit()
    return {"deleted": True}


async def delete_read_notifications_controller(
    session: AsyncSession,
    user: User,
) -> dict[str, int]:
    count = await notification_repo.delete_read_notifications(session, user.id)
    await session.commit()
    return {"deleted": count}
