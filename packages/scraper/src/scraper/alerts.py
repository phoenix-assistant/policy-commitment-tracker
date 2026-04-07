"""Alert system for document changes."""

import asyncio
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Any

import httpx
import structlog

from .config import settings
from .diff import DiffResult

logger = structlog.get_logger()


class AlertSender:
    """Send alerts via email and webhooks."""

    def __init__(self):
        self.http_client: httpx.AsyncClient | None = None

    async def __aenter__(self):
        self.http_client = httpx.AsyncClient(timeout=30)
        return self

    async def __aexit__(self, *args):
        if self.http_client:
            await self.http_client.aclose()

    def _build_email_html(
        self,
        company_name: str,
        document_name: str,
        document_url: str,
        diff: DiffResult,
    ) -> str:
        """Build HTML email content."""
        changes_html = []

        for block in diff.blocks:
            if block.change_type.value == "added":
                changes_html.append(
                    f'<div style="background:#d4edda;padding:10px;margin:5px 0;border-left:3px solid #28a745;">'
                    f'<strong>Added:</strong><pre style="margin:5px 0;white-space:pre-wrap;">{block.new_text}</pre></div>'
                )
            elif block.change_type.value == "removed":
                changes_html.append(
                    f'<div style="background:#f8d7da;padding:10px;margin:5px 0;border-left:3px solid #dc3545;">'
                    f'<strong>Removed:</strong><pre style="margin:5px 0;white-space:pre-wrap;">{block.old_text}</pre></div>'
                )
            elif block.change_type.value == "modified":
                changes_html.append(
                    f'<div style="background:#fff3cd;padding:10px;margin:5px 0;border-left:3px solid #ffc107;">'
                    f'<strong>Modified:</strong>'
                    f'<div style="background:#f8d7da;padding:5px;margin:5px 0;"><strong>Was:</strong><pre style="margin:0;white-space:pre-wrap;">{block.old_text}</pre></div>'
                    f'<div style="background:#d4edda;padding:5px;margin:5px 0;"><strong>Now:</strong><pre style="margin:0;white-space:pre-wrap;">{block.new_text}</pre></div>'
                    f'</div>'
                )

        return f"""
        <html>
        <body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;max-width:800px;margin:0 auto;padding:20px;">
            <h2 style="color:#333;">📋 Policy Document Changed</h2>
            <p><strong>Company:</strong> {company_name}</p>
            <p><strong>Document:</strong> <a href="{document_url}">{document_name}</a></p>
            <p><strong>Significance Score:</strong> {diff.significance_score:.2f}</p>
            <p><strong>Changes:</strong> +{diff.additions_count} additions, -{diff.deletions_count} deletions, ~{diff.modifications_count} modifications</p>
            
            <h3 style="color:#666;margin-top:30px;">Changes</h3>
            {''.join(changes_html)}
            
            <hr style="margin-top:30px;border:none;border-top:1px solid #eee;">
            <p style="color:#666;font-size:12px;">
                Policy Commitment Tracker | <a href="https://policytracker.org">View Full Diff</a>
            </p>
        </body>
        </html>
        """

    def _build_email_text(
        self,
        company_name: str,
        document_name: str,
        document_url: str,
        diff: DiffResult,
    ) -> str:
        """Build plain text email content."""
        lines = [
            f"Policy Document Changed",
            f"",
            f"Company: {company_name}",
            f"Document: {document_name}",
            f"URL: {document_url}",
            f"Significance: {diff.significance_score:.2f}",
            f"Changes: +{diff.additions_count}, -{diff.deletions_count}, ~{diff.modifications_count}",
            f"",
            f"---",
            f"",
        ]

        for block in diff.blocks:
            if block.change_type.value == "added":
                lines.append(f"ADDED:\n{block.new_text}\n")
            elif block.change_type.value == "removed":
                lines.append(f"REMOVED:\n{block.old_text}\n")
            elif block.change_type.value == "modified":
                lines.append(f"MODIFIED:\nWas: {block.old_text}\nNow: {block.new_text}\n")

        return "\n".join(lines)

    async def send_email(
        self,
        to_email: str,
        company_name: str,
        document_name: str,
        document_url: str,
        diff: DiffResult,
    ) -> bool:
        """Send email alert."""
        if not settings.smtp_host:
            logger.warning("smtp_not_configured")
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"Policy Change: {company_name} - {document_name}"
            msg["From"] = settings.alert_from_email
            msg["To"] = to_email

            text_content = self._build_email_text(
                company_name, document_name, document_url, diff
            )
            html_content = self._build_email_html(
                company_name, document_name, document_url, diff
            )

            msg.attach(MIMEText(text_content, "plain"))
            msg.attach(MIMEText(html_content, "html"))

            # Send in executor to avoid blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._send_smtp, msg)

            logger.info("email_sent", to=to_email, document=document_name)
            return True

        except Exception as e:
            logger.error("email_send_failed", to=to_email, error=str(e))
            return False

    def _send_smtp(self, msg: MIMEMultipart):
        """Synchronous SMTP send."""
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls()
            if settings.smtp_user and settings.smtp_password:
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)

    async def send_webhook(
        self,
        webhook_url: str,
        company_name: str,
        document_name: str,
        document_url: str,
        diff: DiffResult,
    ) -> bool:
        """Send webhook alert."""
        if not self.http_client:
            raise RuntimeError("Client not initialized")

        payload = {
            "event": "document_changed",
            "company": company_name,
            "document": document_name,
            "document_url": document_url,
            "significance_score": diff.significance_score,
            "additions": diff.additions_count,
            "deletions": diff.deletions_count,
            "modifications": diff.modifications_count,
            "diff": diff.to_json(),
        }

        try:
            response = await self.http_client.post(webhook_url, json=payload)
            response.raise_for_status()
            logger.info("webhook_sent", url=webhook_url, document=document_name)
            return True
        except Exception as e:
            logger.error("webhook_send_failed", url=webhook_url, error=str(e))
            return False


async def send_change_alerts(
    alerts: list[dict[str, Any]],
    company_name: str,
    document_name: str,
    document_url: str,
    diff: DiffResult,
) -> dict[str, int]:
    """Send alerts to all subscribers."""
    results = {"email_sent": 0, "email_failed": 0, "webhook_sent": 0, "webhook_failed": 0}

    async with AlertSender() as sender:
        for alert in alerts:
            # Check significance threshold
            if diff.significance_score < alert.get("min_significance", 0):
                continue

            if alert.get("email"):
                success = await sender.send_email(
                    alert["email"], company_name, document_name, document_url, diff
                )
                if success:
                    results["email_sent"] += 1
                else:
                    results["email_failed"] += 1

            if alert.get("webhook_url"):
                success = await sender.send_webhook(
                    alert["webhook_url"], company_name, document_name, document_url, diff
                )
                if success:
                    results["webhook_sent"] += 1
                else:
                    results["webhook_failed"] += 1

    return results
