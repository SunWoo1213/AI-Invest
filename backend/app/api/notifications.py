import logging

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_db
from ..models import User
from ..schemas import (
    ChannelConnectResponse,
    EmailConfirmRequest,
    EmailVerifyRequest,
    NotificationChannelResponse,
    NotificationHistoryResponse,
    NotificationPreferenceResponse,
    NotificationPreferenceUpdate,
    NotificationTestRequest,
    NotificationTestResponse,
    TelegramConnectRequest,
    TelegramVerifyRequest,
)
from ..services.notification_service import (
    create_channel_verification,
    create_test_notification,
    delete_channel,
    get_delivery_configuration_status,
    get_or_create_preferences,
    list_channels,
    list_history,
    VerificationCooldownError,
    send_email_verification_code,
    send_telegram_verification_code,
    send_welcome_notification_for_channel,
    update_preferences,
    verify_channel,
)
from ..services.subscription_service import get_user_entitlements
from .deps import get_current_user, require_notification_access

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])
logger = logging.getLogger(__name__)


def _preference_response(preference) -> NotificationPreferenceResponse:
    return NotificationPreferenceResponse(
        telegram_enabled=preference.telegram_enabled,
        email_enabled=preference.email_enabled,
        price_change_enabled=preference.price_change_enabled,
        news_enabled=preference.news_enabled,
        report_enabled=preference.report_enabled,
        daily_digest_enabled=preference.daily_digest_enabled,
        price_change_threshold_percent=preference.price_change_threshold_percent,
        quiet_hours_start=preference.quiet_hours_start,
        quiet_hours_end=preference.quiet_hours_end,
        timezone=preference.timezone,
        updated_at=preference.updated_at,
    )


@router.get("/preferences", response_model=NotificationPreferenceResponse)
async def get_preferences(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    preference = await get_or_create_preferences(db, current_user.id)
    return _preference_response(preference)


@router.put("/preferences", response_model=NotificationPreferenceResponse)
async def put_preferences(
    payload: NotificationPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    updates = payload.model_dump(exclude_unset=True)
    # 외부 발송 채널(telegram/email)을 켜는 변경만 PLUS 이상으로 제한한다.
    # 끄기/in_app 알림 타입 토글은 모든 등급에서 허용한다.
    enabling_external = updates.get("telegram_enabled") is True or updates.get("email_enabled") is True
    if enabling_external:
        entitlements = await get_user_entitlements(current_user, db)
        if not entitlements.can_use_notifications:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Email/Telegram notifications require an active Plus or Pro subscription.",
            )
    preference = await update_preferences(
        db,
        current_user.id,
        updates,
    )
    return _preference_response(preference)


async def _create_verification_or_429(db: AsyncSession, *, user_id: int, channel: str, destination: str):
    try:
        return await create_channel_verification(db, user_id=user_id, channel=channel, destination=destination)
    except VerificationCooldownError as exc:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=str(exc)) from exc


@router.get("/channels", response_model=list[NotificationChannelResponse])
async def get_channels(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await list_channels(db, current_user.id)


@router.post("/channels/telegram/connect", response_model=ChannelConnectResponse)
async def connect_telegram(
    payload: TelegramConnectRequest,
    current_user: User = Depends(require_notification_access),
    db: AsyncSession = Depends(get_db),
):
    connection = await _create_verification_or_429(
        db,
        user_id=current_user.id,
        channel="telegram",
        destination=payload.chat_id,
    )
    delivery = await send_telegram_verification_code(db, connection)
    if not delivery.success:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Telegram verification code delivery failed. Start a chat with the bot first and check the chat_id.",
        )
    return ChannelConnectResponse(
        channel="telegram",
        verification_code=None,
        verification_expires_at=connection.verification_expires_at,
        message="A verification code has been sent to your Telegram chat.",
    )


@router.post("/channels/telegram/verify", response_model=NotificationChannelResponse)
async def verify_telegram(
    payload: TelegramVerifyRequest,
    current_user: User = Depends(require_notification_access),
    db: AsyncSession = Depends(get_db),
):
    try:
        connection = await verify_channel(
            db,
            user_id=current_user.id,
            channel="telegram",
            code=payload.code,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    try:
        await send_welcome_notification_for_channel(
            db,
            user_id=current_user.id,
            channel="telegram",
            destination=connection.destination,
        )
    except Exception as exc:  # pragma: no cover - defensive guard for provider/db failures
        await db.rollback()
        logger.warning("Telegram welcome notification failed after channel verification: %s", exc)
    return connection


@router.delete("/channels/telegram", status_code=status.HTTP_204_NO_CONTENT)
async def disconnect_telegram(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await delete_channel(db, user_id=current_user.id, channel="telegram")


@router.post("/channels/email/verify", response_model=ChannelConnectResponse)
async def request_email_verification(
    payload: EmailVerifyRequest,
    current_user: User = Depends(require_notification_access),
    db: AsyncSession = Depends(get_db),
):
    destination = str(payload.email or current_user.email).lower()
    connection = await _create_verification_or_429(
        db,
        user_id=current_user.id,
        channel="email",
        destination=destination,
    )
    delivery = await send_email_verification_code(db, connection)
    if not delivery.success:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Gmail verification code delivery failed. {delivery.error_message}",
        )
    return ChannelConnectResponse(
        channel="email",
        verification_code=None,
        verification_expires_at=connection.verification_expires_at,
        message="A Gmail verification code has been sent.",
    )


@router.post("/channels/email/confirm", response_model=NotificationChannelResponse)
async def confirm_email(
    payload: EmailConfirmRequest,
    current_user: User = Depends(require_notification_access),
    db: AsyncSession = Depends(get_db),
):
    destination = str(payload.email).lower() if payload.email else None
    try:
        connection = await verify_channel(
            db,
            user_id=current_user.id,
            channel="email",
            code=payload.code,
            destination=destination,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    try:
        await send_welcome_notification_for_channel(
            db,
            user_id=current_user.id,
            channel="email",
            destination=connection.destination,
        )
    except Exception as exc:  # pragma: no cover - defensive guard for provider/db failures
        await db.rollback()
        logger.warning("Email welcome notification failed after channel verification: %s", exc)
    return connection


@router.delete("/channels/email", status_code=status.HTTP_204_NO_CONTENT)
async def disconnect_email(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await delete_channel(db, user_id=current_user.id, channel="email")


@router.get("/history", response_model=list[NotificationHistoryResponse])
async def get_history(
    limit: int = Query(default=50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await list_history(db, user_id=current_user.id, limit=limit)


@router.post("/test", response_model=NotificationTestResponse)
async def send_test_notification(
    payload: NotificationTestRequest,
    current_user: User = Depends(require_notification_access),
    db: AsyncSession = Depends(get_db),
):
    created, sent, failed = await create_test_notification(
        db,
        user_id=current_user.id,
        ticker=payload.ticker,
        message=payload.message,
    )
    return NotificationTestResponse(
        created_events=created,
        sent_events=sent,
        failed_events=failed,
        message="Test notification processing completed.",
        delivery_status=get_delivery_configuration_status(),
    )
