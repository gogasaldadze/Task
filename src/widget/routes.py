from datetime import datetime

from src.throttle import allow_request
from src.db.redis import redis_client

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select

from src.db.main import get_session
from src.db.models import Widget
from src.celery.tasks import process_widget
from .schemas import WidgetCreate, WidgetAccepted, RateLimitStatus

widget_router = APIRouter(prefix="/widgets", tags=["widgets"])


@widget_router.post(
    "",
    response_model=WidgetAccepted,
    status_code=status.HTTP_202_ACCEPTED,
)
async def create_widget(
    payload: WidgetCreate,
    session: AsyncSession = Depends(get_session),
    x_user_id: str = Header(default=None, alias="X-User-ID"),
    x_priority_request: bool = Header(False, alias="X-Priority-Request"),
):
    if not x_user_id:
        raise HTTPException(status_code=400, detail="X-User-ID header is required")

    if x_priority_request:
        allowed, retry_after = await allow_request(
            redis_client,
            key=f"rl:priority:{x_user_id}",
            limit=2,
            window_seconds=3600,
        )
        if not allowed:
            raise HTTPException(
                status_code=429,
                detail="priority_requests_per_hour_exceeded",
                headers={"Retry-After": str(retry_after)},
            )
    else:
        allowed, retry_after = await allow_request(
            redis_client,
            key=f"rl:normal:{x_user_id}",
            limit=5,
            window_seconds=60,
        )
        if not allowed:
            raise HTTPException(
                status_code=429,
                detail="widgets_per_minute_exceeded",
                headers={"Retry-After": str(retry_after)},
            )

    widget = Widget(
        name=payload.name,
        complexity_score=payload.complexity_score,
        status="pending",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    session.add(widget)
    await session.commit()
    await session.refresh(widget)

    process_widget.delay(widget.id)

    return WidgetAccepted(id=widget.id, status=widget.status)


@widget_router.get("/{widget_id}", response_model=WidgetAccepted)
async def get_widget(
    widget_id: int,
    session: AsyncSession = Depends(get_session),
    x_user_id: str = Header(default=None, alias="X-User-ID"),
):
    if not x_user_id:
        raise HTTPException(status_code=400, detail="X-User-ID header is required")

    result = await session.execute(select(Widget).where(Widget.id == widget_id))
    widget = result.scalar_one_or_none()
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")

    return WidgetAccepted(id=widget.id, status=widget.status)


@widget_router.get(
    "/rate-limit/status",
    response_model=RateLimitStatus,
)
async def get_rate_limit_status(
    x_user_id: str = Header(default=None, alias="X-User-ID"),
):
    """Check current rate limit status for the user."""
    if not x_user_id:
        raise HTTPException(status_code=400, detail="X-User-ID header is required")

    # Get normal rate limit info
    normal_key = f"rl:normal:{x_user_id}"
    priority_key = f"rl:priority:{x_user_id}"

    normal_count = await redis_client.get(normal_key)
    normal_count = int(normal_count) if normal_count else 0
    normal_ttl = await redis_client.ttl(normal_key)
    normal_reset = max(normal_ttl, 0) if normal_ttl > 0 else 0

    priority_count = await redis_client.get(priority_key)
    priority_count = int(priority_count) if priority_count else 0
    priority_ttl = await redis_client.ttl(priority_key)
    priority_reset = max(priority_ttl, 0) if priority_ttl > 0 else 0

    return RateLimitStatus(
        normal_requests_used=normal_count,
        normal_requests_limit=5,
        normal_requests_remaining=max(5 - normal_count, 0),
        normal_reset_seconds=normal_reset,
        priority_requests_used=priority_count,
        priority_requests_limit=2,
        priority_requests_remaining=max(2 - priority_count, 0),
        priority_reset_seconds=priority_reset,
    )
