
from datetime import datetime

from sqlalchemy.orm import Session

from models.notification import Notification
from models.complaint_history import ComplaintHistory


# ============================================================
# 1. CREATE NOTIFICATION
# ============================================================

def create_notification(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    complaint_id: int = None,
    notification_type: str = "general"
):
    if not user_id:
        raise ValueError("User ID is required.")

    if not title or not title.strip():
        raise ValueError("Notification title is required.")

    if not message or not message.strip():
        raise ValueError("Notification message is required.")

    notification = Notification(
        user_id=user_id,
        title=title.strip(),
        message=message.strip(),
        complaint_id=complaint_id,
        notification_type=notification_type,
        is_read=False,
        created_at=datetime.utcnow()
    )

    db.add(notification)
    db.commit()
    db.refresh(notification)

    return notification


# ============================================================
# 2. GET USER NOTIFICATIONS
# ============================================================

def get_user_notifications(
    db: Session,
    user_id: int,
    limit: int = 50
):
    limit = max(1, min(limit, 100))

    return (
        db.query(Notification)
        .filter(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
        .limit(limit)
        .all()
    )


# ============================================================
# 3. GET UNREAD NOTIFICATION COUNT
# ============================================================

def get_unread_notification_count(
    db: Session,
    user_id: int
):
    return (
        db.query(Notification)
        .filter(
            Notification.user_id == user_id,
            Notification.is_read == False
        )
        .count()
    )


# ============================================================
# 4. MARK ONE NOTIFICATION AS READ
# ============================================================

def mark_notification_as_read(
    db: Session,
    notification_id: int,
    user_id: int
):
    notification = (
        db.query(Notification)
        .filter(
            Notification.id == notification_id,
            Notification.user_id == user_id
        )
        .first()
    )

    if not notification:
        return None

    notification.is_read = True

    db.commit()
    db.refresh(notification)

    return notification


# ============================================================
# 5. MARK ALL NOTIFICATIONS AS READ
# ============================================================

def mark_all_notifications_as_read(
    db: Session,
    user_id: int
):
    db.query(Notification).filter(
        Notification.user_id == user_id,
        Notification.is_read == False
    ).update(
        {"is_read": True},
        synchronize_session=False
    )

    db.commit()

    return True


# ============================================================
# 6. ADD COMPLAINT HISTORY
# ============================================================

def add_complaint_history(
    db: Session,
    complaint_id: int,
    changed_by: int,
    previous_status: str,
    new_status: str,
    remarks: str = None
):
    if not complaint_id:
        raise ValueError("Complaint ID is required.")

    if not new_status:
        raise ValueError("New status is required.")

    history = ComplaintHistory(
        complaint_id=complaint_id,
        changed_by=changed_by,
        previous_status=previous_status,
        new_status=new_status,
        remarks=remarks,
        created_at=datetime.utcnow()
    )

    db.add(history)
    db.commit()
    db.refresh(history)

    return history


# ============================================================
# 7. GET COMPLAINT HISTORY
# ============================================================

def get_complaint_history(
    db: Session,
    complaint_id: int
):
    return (
        db.query(ComplaintHistory)
        .filter(
            ComplaintHistory.complaint_id == complaint_id
        )
        .order_by(ComplaintHistory.created_at.asc())
        .all()
    )


# ============================================================
# 8. NOTIFY CITIZEN ABOUT STATUS UPDATE
# ============================================================

def notify_complaint_status_update(
    db: Session,
    citizen_id: int,
    complaint_id: int,
    previous_status: str,
    new_status: str
):
    return create_notification(
        db=db,
        user_id=citizen_id,
        title="Complaint Status Updated",
        message=(
            f"Your complaint #{complaint_id} status "
            f"has changed from {previous_status} to {new_status}."
        ),
        complaint_id=complaint_id,
        notification_type="status_update"
    )


# ============================================================
# 9. NOTIFY OFFICER ABOUT ASSIGNMENT
# ============================================================

def notify_complaint_assigned(
    db: Session,
    officer_id: int,
    complaint_id: int
):
    return create_notification(
        db=db,
        user_id=officer_id,
        title="New Complaint Assigned",
        message=(
            f"Complaint #{complaint_id} has been assigned to you. "
            "Please review and take the necessary action."
        ),
        complaint_id=complaint_id,
        notification_type="assignment"
    )


# ============================================================
# 10. NOTIFY CITIZEN ABOUT SUBMISSION
# ============================================================

def notify_complaint_submitted(
    db: Session,
    citizen_id: int,
    complaint_id: int
):
    return create_notification(
        db=db,
        user_id=citizen_id,
        title="Complaint Submitted Successfully",
        message=(
            f"Your complaint #{complaint_id} has been submitted "
            "successfully. You can track its progress from your dashboard."
        ),
        complaint_id=complaint_id,
        notification_type="submission"
    )
