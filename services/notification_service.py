
from datetime import datetime

from sqlalchemy.orm import Session

from models.notification import Notification
from models.complaint_history import ComplaintHistory


# ============================================================
# NOTIFICATION FUNCTIONS
# ============================================================

def create_notification(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    complaint_id: int = None,
    notification_type: str = "general"
):
    """
    Create a notification for a user.
    """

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


def get_user_notifications(
    db: Session,
    user_id: int,
    limit: int = 50
):
    """
    Get the latest notifications for a particular user.
    """

    return (
        db.query(Notification)
        .filter(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
        .limit(limit)
        .all()
    )


def get_unread_notification_count(
    db: Session,
    user_id: int
):
    """
    Return the number of unread notifications.
    """

    return (
        db.query(Notification)
        .filter(
            Notification.user_id == user_id,
            Notification.is_read == False
        )
        .count()
    )


def mark_notification_as_read(
    db: Session,
    notification_id: int,
    user_id: int
):
    """
    Mark a notification as read.
    A user can only update their own notification.
    """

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


def mark_all_notifications_as_read(
    db: Session,
    user_id: int
):
    """
    Mark all notifications belonging to a user as read.
    """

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
# COMPLAINT HISTORY FUNCTIONS
# ============================================================

def add_complaint_history(
    db: Session,
    complaint_id: int,
    changed_by: int,
    old_status: str,
    new_status: str,
    remarks: str = None
):
    """
    Record a complaint status change in its history.
    """

    if not complaint_id:
        raise ValueError("Complaint ID is required.")

    if not changed_by:
        raise ValueError("User ID is required.")

    history = ComplaintHistory(
        complaint_id=complaint_id,
        changed_by=changed_by,
        old_status=old_status,
        new_status=new_status,
        remarks=remarks,
        created_at=datetime.utcnow()
    )

    db.add(history)
    db.commit()
    db.refresh(history)

    return history


def get_complaint_history(
    db: Session,
    complaint_id: int
):
    """
    Get the complete history of a complaint.
    """

    return (
        db.query(ComplaintHistory)
        .filter(
            ComplaintHistory.complaint_id == complaint_id
        )
        .order_by(ComplaintHistory.created_at.asc())
        .all()
    )


# ============================================================
# COMPLAINT UPDATE NOTIFICATIONS
# ============================================================

def notify_complaint_status_update(
    db: Session,
    citizen_id: int,
    complaint_id: int,
    old_status: str,
    new_status: str
):
    """
    Notify a citizen when their complaint status changes.
    """

    title = "Complaint Status Updated"

    message = (
        f"Your complaint #{complaint_id} status "
        f"has changed from {old_status} to {new_status}."
    )

    return create_notification(
        db=db,
        user_id=citizen_id,
        title=title,
        message=message,
        complaint_id=complaint_id,
        notification_type="status_update"
    )


def notify_complaint_assigned(
    db: Session,
    officer_id: int,
    complaint_id: int
):
    """
    Notify an officer when a complaint is assigned to them.
    """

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


def notify_complaint_submitted(
    db: Session,
    citizen_id: int,
    complaint_id: int
):
    """
    Notify a citizen after successfully submitting a complaint.
    """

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
