from typing import Any

from tests.mocks.mock_mail_service import mock_mail_service
from tests.mocks.mock_notifier_client import MockNotifierClient


def get_mock_notifier_from_service(service: Any) -> MockNotifierClient | None:
    """Lấy MockNotifierClient instance từ service để kiểm tra trong tests"""
    if hasattr(service, 'noti_service') and isinstance(service.noti_service, MockNotifierClient):
        return service.noti_service
    return None


def assert_email_sent_via_mail_service(
    to_email: str,
    subject: str | None = None,
    body_contains: str | None = None
) -> bool:
    """Kiểm tra xem email đã được gửi qua mail service không"""
    sent_emails = mock_mail_service.get_sent_emails()

    for email in sent_emails:
        if email["to_email"] == to_email:
            if subject is None or email["subject"] == subject:
                if body_contains is None or body_contains in email["body"]:
                    return True
    return False


def assert_notification_sent_via_notifier(
    notifier: MockNotifierClient,
    user_id: int,
    subject: str | None = None
) -> bool:
    """Kiểm tra xem notification đã được gửi qua NotifierClient không"""
    return notifier.was_notification_sent_to_user(user_id, subject)


def get_sent_emails_count() -> int:
    """Lấy số lượng email đã gửi qua mail service"""
    return mock_mail_service.get_email_count()


def get_sent_notifications_count(notifier: MockNotifierClient) -> int:
    """Lấy số lượng notification đã gửi qua NotifierClient"""
    return len(notifier.sent_notifications)


def get_all_sent_emails() -> list[dict[str, Any]]:
    """Lấy tất cả email đã gửi qua mail service"""
    return mock_mail_service.get_sent_emails()


def get_all_sent_notifications(notifier: MockNotifierClient) -> list[dict[str, Any]]:
    """Lấy tất cả notification đã gửi qua NotifierClient"""
    return notifier.sent_notifications


def clear_email_history() -> None:
    """Xóa lịch sử email đã gửi - hữu ích cho việc reset giữa các test"""
    mock_mail_service.clear_history()


def clear_notification_history(notifier: MockNotifierClient) -> None:
    """Xóa lịch sử notification đã gửi - hữu ích cho việc reset giữa các test"""
    notifier.clear_history()


def print_email_debug_info() -> None:
    """In thông tin debug về email đã gửi - hữu ích cho debugging tests"""
    emails = get_all_sent_emails()
    print("\n=== EMAIL DEBUG INFO ===")
    print(f"Total emails sent: {len(emails)}")
    for i, email in enumerate(emails, 1):
        print(f"Email {i}:")
        print(f"  To: {email['to_email']}")
        print(f"  Subject: {email['subject']}")
        print(f"  Body preview: {email['body'][:100]}...")
        print(f"  From: {email['from_email']}")
        print(f"  Status: {email['status']}")
        print()


def print_notification_debug_info(notifier: MockNotifierClient) -> None:
    """In thông tin debug về notification đã gửi - hữu ích cho debugging tests"""
    notifications = get_all_sent_notifications(notifier)
    print("\n=== NOTIFICATION DEBUG INFO ===")
    print(f"Total notifications sent: {len(notifications)}")
    for i, notification in enumerate(notifications, 1):
        print(f"Notification {i}:")
        print(f"  To users: {notification.get('to_list_user_id', [])}")
        print(f"  Subject: {notification.get('subject', 'N/A')}")
        print(f"  Content preview: {str(notification.get('content', ''))[:100]}...")
        print(f"  Type: {notification.get('type', 'N/A')}")
        print()


# Convenience functions để sử dụng trong tests
def assert_no_emails_sent() -> bool:
    """Kiểm tra xem không có email nào được gửi"""
    return get_sent_emails_count() == 0


def assert_no_notifications_sent(notifier: MockNotifierClient) -> bool:
    """Kiểm tra xem không có notification nào được gửi"""
    return get_sent_notifications_count(notifier) == 0


def assert_exactly_n_emails_sent(n: int) -> bool:
    """Kiểm tra xem đúng n email được gửi"""
    return get_sent_emails_count() == n


def assert_exactly_n_notifications_sent(notifier: MockNotifierClient, n: int) -> bool:
    """Kiểm tra xem đúng n notification được gửi"""
    return get_sent_notifications_count(notifier) == n
