import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.html import MIMEText as MIMEHtml
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from jinja2 import Template
from app.core.config import settings


class PushService:
    """Email push service for viral content summaries"""

    def __init__(self):
        self.smtp_host = settings.smtp_host
        self.smtp_port = settings.smtp_port
        self.smtp_user = settings.smtp_user
        self.smtp_password = settings.smtp_password
        self.email_from = settings.email_from

    def send_daily_digest(self, recipient_email: str, viral_contents: List[Dict[str, Any]]) -> bool:
        """Send daily digest of viral content"""
        if not self._is_configured():
            return False

        try:
            subject = f"📈 Viral Content Daily Digest - {datetime.now().strftime('%Y-%m-%d')}"

            html_content = self._generate_daily_digest_html(viral_contents)
            text_content = self._generate_daily_digest_text(viral_contents)

            return self._send_email(
                recipient_email=recipient_email,
                subject=subject,
                html_content=html_content,
                text_content=text_content
            )

        except Exception as e:
            print(f"Failed to send daily digest: {str(e)}")
            return False

    def send_alert(self, recipient_email: str, content: Dict[str, Any]) -> bool:
        """Send immediate alert for high-viral potential content"""
        if not self._is_configured():
            return False

        try:
            subject = f"🚨 High Viral Potential: {content.get('title', 'Untitled')[:50]}..."

            html_content = self._generate_alert_html(content)
            text_content = self._generate_alert_text(content)

            return self._send_email(
                recipient_email=recipient_email,
                subject=subject,
                html_content=html_content,
                text_content=text_content
            )

        except Exception as e:
            print(f"Failed to send alert: {str(e)}")
            return False

    def test_connection(self) -> bool:
        """Test SMTP connection"""
        if not self._is_configured():
            return False

        try:
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.quit()
            return True
        except Exception as e:
            print(f"SMTP connection test failed: {str(e)}")
            return False

    def _send_email(
        self,
        recipient_email: str,
        subject: str,
        html_content: str,
        text_content: str
    ) -> bool:
        """Send email using SMTP"""
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.email_from
            msg['To'] = recipient_email

            # Add both text and HTML parts
            part1 = MIMEText(text_content, 'plain', 'utf-8')
            part2 = MIMEHtml(html_content, 'html', 'utf-8')

            msg.attach(part1)
            msg.attach(part2)

            # Send email
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)
            server.quit()

            return True

        except Exception as e:
            print(f"Failed to send email: {str(e)}")
            return False

    def _generate_daily_digest_html(self, contents: List[Dict[str, Any]]) -> str:
        """Generate HTML content for daily digest"""
        template_str = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>Viral Content Daily Digest</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }
                .container { max-width: 600px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
                .header { text-align: center; border-bottom: 2px solid #007bff; padding-bottom: 20px; margin-bottom: 20px; }
                .content-item { margin-bottom: 20px; padding: 15px; border-left: 4px solid #007bff; background-color: #f8f9fa; }
                .score { font-size: 24px; font-weight: bold; color: #28a745; margin-bottom: 5px; }
                .title { font-size: 18px; font-weight: bold; margin-bottom: 10px; color: #333; }
                .platform { background-color: #007bff; color: white; padding: 2px 8px; border-radius: 12px; font-size: 12px; margin-right: 10px; }
                .summary { margin-bottom: 10px; color: #666; }
                .reasons { margin-bottom: 10px; }
                .reasons ul { margin: 0; padding-left: 20px; }
                .footer { text-align: center; margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; color: #666; font-size: 12px; }
                .btn { background-color: #007bff; color: white; padding: 8px 16px; text-decoration: none; border-radius: 4px; display: inline-block; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📈 Viral Content Daily Digest</h1>
                    <p>{{ date }}</p>
                    <p>Found <strong>{{ count }}</strong> high-potential content items</p>
                </div>

                {% for item in contents %}
                <div class="content-item">
                    <div class="score">Score: {{ "%.2f"|format(item.score) }}</div>
                    <div class="title">{{ item.title }}</div>
                    <div>
                        <span class="platform">{{ item.platform|upper }}</span>
                        <span>{{ item.author }}</span>
                    </div>
                    {% if item.cover_url %}
                    <img src="{{ item.cover_url }}" alt="Cover" style="max-width: 200px; height: auto; margin: 10px 0; border-radius: 4px;">
                    {% endif %}
                    <div class="summary">{{ item.summary }}</div>
                    {% if item.reasons %}
                    <div class="reasons">
                        <strong>Viral indicators:</strong>
                        <ul>
                        {% for reason in item.reasons %}
                        <li>{{ reason }}</li>
                        {% endfor %}
                        </ul>
                    </div>
                    {% endif %}
                    <a href="{{ item.url }}" class="btn" target="_blank">View Content</a>
                </div>
                {% endfor %}

                <div class="footer">
                    <p>Sent from NewsDetector - AI-powered viral content detection platform</p>
                    <p>You received this email because you subscribed to daily digests.</p>
                </div>
            </div>
        </body>
        </html>
        """

        template = Template(template_str)
        return template.render(
            date=datetime.now().strftime("%Y-%m-%d"),
            count=len(contents),
            contents=contents
        )

    def _generate_daily_digest_text(self, contents: List[Dict[str, Any]]) -> str:
        """Generate text content for daily digest"""
        lines = [
            f"Viral Content Daily Digest - {datetime.now().strftime('%Y-%m-%d')}",
            f"Found {len(contents)} high-potential content items",
            "=" * 50
        ]

        for i, item in enumerate(contents, 1):
            lines.extend([
                f"\n{i}. {item.title}",
                f"   Score: {item.score:.2f}",
                f"   Platform: {item.platform.upper()}",
                f"   Author: {item.author}",
                f"   Summary: {item.summary}",
            ])
            if item.reasons:
                lines.append(f"   Viral indicators: {', '.join(item.reasons)}")
            lines.append(f"   Link: {item.url}")

        lines.extend([
            "\n" + "=" * 50,
            "Sent from NewsDetector - AI-powered viral content detection platform"
        ])

        return "\n".join(lines)

    def _generate_alert_html(self, content: Dict[str, Any]) -> str:
        """Generate HTML content for high-viral alert"""
        return f"""
        <!DOCTYPE html>
        <html>
        <body style="font-family: Arial, sans-serif;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #dc3545;">🚨 High Viral Potential Alert</h2>
                <div style="border-left: 4px solid #dc3545; padding: 15px; background-color: #f8d7da;">
                    <h3>{content.get('title', 'Untitled')}</h3>
                    <p><strong>Score:</strong> {content.get('score', 0):.2f}</p>
                    <p><strong>Platform:</strong> {content.get('platform', 'Unknown').upper()}</p>
                    <p><strong>Summary:</strong> {content.get('summary', 'No summary available')}</p>
                    <a href="{content.get('url', '#')}" style="background-color: #007bff; color: white; padding: 8px 16px; text-decoration: none; border-radius: 4px;">View Content</a>
                </div>
            </div>
        </body>
        </html>
        """

    def _generate_alert_text(self, content: Dict[str, Any]) -> str:
        """Generate text content for high-viral alert"""
        return f"""
        High Viral Potential Alert - {datetime.now().strftime('%Y-%m-%d %H:%M')}

        Title: {content.get('title', 'Untitled')}
        Score: {content.get('score', 0):.2f}
        Platform: {content.get('platform', 'Unknown').upper()}
        Summary: {content.get('summary', 'No summary available')}

        View: {content.get('url', '#')}
        """

    def _is_configured(self) -> bool:
        """Check if email service is properly configured"""
        return all([
            self.smtp_host,
            self.smtp_port,
            self.smtp_user,
            self.smtp_password,
            self.email_from
        ])