from typing import Any


class MockMailService:
    """Mock MailService để sử dụng trong tests, bỏ qua việc gửi email thực tế"""

    def __init__(self) -> None:
        # Lưu trữ các email đã được "gửi" để kiểm tra trong tests
        self.sent_emails: list[dict[str, Any]] = []

    def clear_history(self) -> None:
        """Xóa lịch sử các email đã gửi - hữu ích cho việc reset giữa các test"""
        self.sent_emails.clear()

    async def send_mail(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_email: str | None = None,
        **kwargs: Any
    ) -> dict[str, Any]:
        """Mock send_mail function - lưu thông tin email thay vì gửi thực tế"""
        email_data = {
            "to_email": to_email,
            "subject": subject,
            "body": body,
            "from_email": from_email,
            "kwargs": kwargs,
            "status": "sent",
            "timestamp": "2024-01-01T00:00:00Z"  # Mock timestamp
        }

        self.sent_emails.append(email_data)

        # Trả về response giả giống như mail service thực
        return {
            "success": True,
            "message": "Email sent successfully (mocked)",
            "email_id": f"mock_email_{len(self.sent_emails)}"
        }

    # Utility methods để kiểm tra trong tests
    def get_sent_emails(self) -> list[dict[str, Any]]:
        """Lấy danh sách tất cả email đã gửi"""
        return self.sent_emails.copy()

    def get_emails_to(self, email: str) -> list[dict[str, Any]]:
        """Lấy tất cả email gửi đến một địa chỉ cụ thể"""
        return [e for e in self.sent_emails if e["to_email"] == email]

    def get_emails_with_subject(self, subject: str) -> list[dict[str, Any]]:
        """Lấy tất cả email có subject cụ thể"""
        return [e for e in self.sent_emails if e["subject"] == subject]

    def was_email_sent_to(self, email: str, subject: str | None = None) -> bool:
        """Kiểm tra xem có email nào được gửi đến địa chỉ cụ thể không"""
        for sent_email in self.sent_emails:
            if sent_email["to_email"] == email:
                if subject is None or sent_email["subject"] == subject:
                    return True
        return False

    def get_email_count(self) -> int:
        """Lấy số lượng email đã gửi"""
        return len(self.sent_emails)


# Global instance để sử dụng trong tests
mock_mail_service = MockMailService()


# Mock function để thay thế send_mail từ cores.component.mail_service
async def mock_send_mail(
    to_email: str,
    subject: str,
    body: str,
    from_email: str | None = None,
    **kwargs: Any
) -> dict[str, Any]:
    """Mock function thay thế cho send_mail từ cores.component.mail_service"""
    return await mock_mail_service.send_mail(
        to_email=to_email,
        subject=subject,
        body=body,
        from_email=from_email,
        **kwargs
    )
