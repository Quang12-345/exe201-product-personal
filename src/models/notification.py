from datetime import datetime

from pydantic import BaseModel, Field


class NotificationItem(BaseModel):
    id: str
    type: str
    title: str
    message: str
    action_url: str | None = None
    metadata: dict = Field(default_factory=dict)
    is_read: bool
    read_at: datetime | None = None
    created_at: datetime


class NotificationListResponse(BaseModel):
    items: list[NotificationItem]
    unread_count: int


class NotificationUnreadCountResponse(BaseModel):
    unread_count: int
