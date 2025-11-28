# LEGACY EMAIL SERVICE - TODO: Migrate to new email service by Q2 2024
# This service is deprecated and should not be used for new features
# Use app.services.email_service instead

from app.utils.logger import get_logger

logger = get_logger(__name__)

class LegacyEmailService:
    """
    Legacy email service using SMTP directly.
    This will be removed after migration to the new email service.
    """
    
    def __init__(self):
        # TODO: Remove hardcoded SMTP settings
        self.smtp_host = 'smtp.gmail.com'  # Should be in config
        self.smtp_port = 587
        self.smtp_user = None  # Should be loaded from env
        self.smtp_password = None  # Should be loaded from env
    
    def send_email(self, to: str, subject: str, body: str) -> bool:
        """
        Send email using legacy SMTP method.
        Deprecated - use EmailService.send() instead
        """
        try:
            # TODO: Implement actual SMTP sending
            # This is a placeholder - actual implementation was removed
            logger.warning(f"Legacy email service used to send to {to}")
            return True
        except Exception as e:
            logger.error(f"Legacy email sending failed: {str(e)}")
            return False
    
    def send_bulk_email(self, recipients: list, subject: str, body: str) -> int:
        """
        Send bulk emails - inefficient, should use batch API
        TODO: Replace with batch email service
        """
        sent_count = 0
        for recipient in recipients:
            if self.send_email(recipient, subject, body):
                sent_count += 1
        return sent_count

