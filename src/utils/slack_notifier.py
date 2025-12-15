"""
Slack Notifier
Sends reports and notifications to Slack
"""
from pathlib import Path
from typing import Optional

from loguru import logger
from slack_sdk.webhook import WebhookClient

from config import settings


class SlackNotifier:
    """Sends notifications to Slack"""

    def __init__(self, webhook_url: Optional[str] = None, channel: Optional[str] = None):
        """
        Initialize Slack notifier

        Args:
            webhook_url: Slack webhook URL (optional, uses settings if not provided)
            channel: Slack channel (optional, uses settings if not provided)
        """
        self.webhook_url = webhook_url or settings.slack_webhook_url
        self.channel = channel or settings.slack_channel

        try:
            self.client = WebhookClient(url=self.webhook_url)
            logger.info(f"SlackNotifier initialized for channel: {self.channel}")
        except Exception as e:
            logger.error(f"Error initializing Slack client: {e}")
            self.client = None

    def send_message(self, text: str, blocks: Optional[list] = None) -> bool:
        """
        Send a simple message to Slack

        Args:
            text: Message text
            blocks: Rich blocks (optional)

        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            logger.error("Slack client not initialized")
            return False

        try:
            if blocks:
                response = self.client.send(text=text, blocks=blocks)
            else:
                response = self.client.send(text=text)

            if response.status_code == 200:
                logger.info("Message sent to Slack successfully")
                return True
            else:
                logger.error(f"Slack API error: {response.status_code} - {response.body}")
                return False

        except Exception as e:
            logger.error(f"Error sending message to Slack: {e}")
            return False

    def send_report_notification(
        self,
        year: int,
        month: int,
        statistics: dict,
        report_path: Optional[str] = None,
    ) -> bool:
        """
        Send report completion notification

        Args:
            year: Year
            month: Month
            statistics: Report statistics
            report_path: Path to generated report (optional)

        Returns:
            True if successful, False otherwise
        """
        # Create rich message blocks
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"📊 {year}년 {month}월 고객만족도 분석 완료",
                    "emoji": True
                }
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*총 응답 수:*\n{statistics.get('total_responses', 0)}개"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*평균 만족도:*\n{statistics.get('avg_satisfaction', 0)}/5"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*추천 의향:*\n{statistics.get('recommendation_rate', 0)}%"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*언어별 응답:*\nEN:{statistics.get('language_distribution', {}).get('en', 0)} JA:{statistics.get('language_distribution', {}).get('ja', 0)} ZH:{statistics.get('language_distribution', {}).get('zh', 0)}"
                    }
                ]
            },
            {
                "type": "divider"
            }
        ]

        # Add report link if provided
        if report_path:
            file_path = Path(report_path)
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"📄 *보고서:* `{file_path.name}`\n파일 경로: `{report_path}`"
                }
            })

        blocks.append({
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": "🤖 Google Gemini AI를 활용하여 자동 생성되었습니다."
                }
            ]
        })

        text = f"{year}년 {month}월 고객만족도 분석이 완료되었습니다."

        return self.send_message(text=text, blocks=blocks)

    def send_error_notification(self, error_message: str, context: Optional[str] = None) -> bool:
        """
        Send error notification

        Args:
            error_message: Error message
            context: Additional context (optional)

        Returns:
            True if successful, False otherwise
        """
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "⚠️ 고객만족도 분석 오류 발생",
                    "emoji": True
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*에러 메시지:*\n```{error_message}```"
                }
            }
        ]

        if context:
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*컨텍스트:*\n{context}"
                }
            })

        blocks.append({
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": "⏰ " + __import__('datetime').datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
            ]
        })

        text = f"고객만족도 분석 중 오류가 발생했습니다: {error_message}"

        return self.send_message(text=text, blocks=blocks)

    def send_start_notification(self, year: int, month: int) -> bool:
        """
        Send analysis start notification

        Args:
            year: Year
            month: Month

        Returns:
            True if successful, False otherwise
        """
        text = f"🚀 {year}년 {month}월 고객만족도 분석을 시작합니다..."

        blocks = [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": text
                }
            }
        ]

        return self.send_message(text=text, blocks=blocks)

    def test_connection(self) -> bool:
        """
        Test Slack connection

        Returns:
            True if connection works, False otherwise
        """
        return self.send_message("✅ Slack 연결 테스트 성공!")
