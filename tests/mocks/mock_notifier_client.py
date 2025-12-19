from datetime import datetime
from typing import Any


class MockNotifierClient:
    """Mock NotifierClient để sử dụng trong tests, bỏ qua việc gửi email thực tế"""

    def __init__(self) -> None:
        # Lưu trữ các email đã được "gửi" để kiểm tra trong tests
        self.sent_notifications: list[dict[str, Any]] = []
        self.sent_emails: list[dict[str, Any]] = []
        self.sent_app_notifications: list[dict[str, Any]] = []
        self.sent_error_messages: list[dict[str, Any]] = []

    def clear_history(self) -> None:
        """Xóa lịch sử các email đã gửi - hữu ích cho việc reset giữa các test"""
        self.sent_notifications.clear()
        self.sent_emails.clear()
        self.sent_app_notifications.clear()
        self.sent_error_messages.clear()

    async def _initialize(self) -> "MockNotifierClient":
        """Mock initialization - không cần thực hiện gì"""
        return self

    async def _send_request(
        self, method: str, endpoint: str, data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Mock send request - trả về response giả"""
        return {
            "status_code": 200,
            "ok": True,
            "endpoint": endpoint,
            "method": method,
            "timestamp": datetime.now().isoformat()
        }

    async def push_notify(
        self,
        request: Any,  # NotificationRequest object
    ) -> dict[str, Any]:
        """Mock push notification - lưu thông tin thay vì gửi thực tế"""
        # Convert request object to dict for storage
        if hasattr(request, 'model_dump'):
            notification_data = request.model_dump()
        elif hasattr(request, 'dict'):
            notification_data = request.dict()
        else:
            notification_data = request.__dict__ if hasattr(request, '__dict__') else {}

        # Xử lý trường hợp to_list_user_id rỗng - bỏ qua thay vì gây lỗi
        to_list_user_id = notification_data.get('to_list_user_id', [])
        if not to_list_user_id or len(to_list_user_id) == 0:
            # Log thông tin debug nhưng không gây lỗi
            print(f"DEBUG: MockNotifierClient - Bỏ qua notification vì to_list_user_id rỗng: {notification_data.get('subject', 'No subject')}")
            return {
                "status_code": 200,
                "ok": True,
                "message": "Notification skipped - no recipients (mocked)",
                "notification_id": f"mock_notification_skipped_{len(self.sent_notifications)}"
            }

        notification_data["timestamp"] = datetime.now().isoformat()

        # Lưu vào lịch sử để kiểm tra trong tests
        self.sent_notifications.append(notification_data)

        return {
            "status_code": 200,
            "ok": True,
            "message": "Notification sent successfully (mocked)",
            "notification_id": f"mock_notification_{len(self.sent_notifications)}"
        }

    async def send_to_app(
        self, user_ids: list[str], title: str, body: str
    ) -> dict[str, Any]:
        """Mock send to app - lưu thông tin thay vì gửi thực tế"""
        app_notification_data = {
            "user_ids": user_ids,
            "title": title,
            "body": body,
            "timestamp": datetime.now().isoformat()
        }

        self.sent_app_notifications.append(app_notification_data)

        return {
            "status_code": 200,
            "ok": True,
            "message": "App notification sent successfully (mocked)"
        }

    async def send_to_email(
        self,
        emails: str,
        subject: str,
        content: str,
        content_type: str = "plain",
    ) -> dict[str, Any]:
        """Mock send to email - lưu thông tin thay vì gửi thực tế"""
        email_data = {
            "emails": emails,
            "subject": subject,
            "content": content,
            "content_type": content_type,
            "timestamp": datetime.now().isoformat()
        }

        self.sent_emails.append(email_data)

        return {
            "status_code": 200,
            "ok": True,
            "message": "Email sent successfully (mocked)"
        }

    async def send_error_message(
        self,
        env: str,
        service_management_id: str,
        error_message: str,
        error_code: str = "500",
        sentry_link: str | None = None,
    ) -> dict[str, Any]:
        """Mock send error message - lưu thông tin thay vì gửi thực tế"""
        error_data = {
            "env": env,
            "service_management_id": service_management_id,
            "error_message": error_message,
            "error_code": error_code,
            "sentry_link": sentry_link,
            "timestamp": datetime.now().isoformat()
        }

        self.sent_error_messages.append(error_data)

        return {
            "status_code": 200,
            "ok": True,
            "message": "Error message sent successfully (mocked)"
        }

    async def send_authorization_code(self, data: dict[str, Any]) -> dict[str, Any]:
        """Mock send authorization code"""
        return {
            "status_code": 200,
            "ok": True,
            "message": "Authorization code sent successfully (mocked)"
        }

    async def authorize(self, data: dict[str, Any]) -> dict[str, Any]:
        """Mock authorize"""
        return {
            "status_code": 200,
            "ok": True,
            "message": "Authorization successful (mocked)"
        }

    async def get_me(self) -> dict[str, Any]:
        """Mock get me"""
        return {
            "status_code": 200,
            "ok": True,
            "data": {
                "user_id": "mock_user",
                "name": "Mock User"
            }
        }

    async def get_contacts(self) -> dict[str, Any]:
        """Mock get contacts"""
        return {
            "status_code": 200,
            "ok": True,
            "data": []
        }

    # Utility methods để kiểm tra trong tests
    def get_last_notification(self) -> dict[str, Any] | None:
        """Lấy notification cuối cùng được gửi"""
        return self.sent_notifications[-1] if self.sent_notifications else None

    def get_notifications_count(self) -> int:
        """Đếm số lượng notification đã gửi"""
        return len(self.sent_notifications)

    def get_notifications_by_subject(self, subject: str) -> list[dict[str, Any]]:
        """Lấy tất cả notification theo subject"""
        return [n for n in self.sent_notifications if n.get("subject") == subject]

    def get_notifications_by_user_id(self, user_id: int) -> list[dict[str, Any]]:
        """Lấy tất cả notification gửi cho user_id cụ thể"""
        return [n for n in self.sent_notifications if user_id in n.get("to_list_user_id", [])]

    def was_notification_sent_to_user(self, user_id: int, subject: str | None = None) -> bool:
        """Kiểm tra xem có notification nào được gửi cho user không"""
        for notification in self.sent_notifications:
            if user_id in notification.get("to_list_user_id", []):
                if subject is None or notification.get("subject") == subject:
                    return True
        return False
