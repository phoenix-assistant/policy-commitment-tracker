"""S3/Object storage for document snapshots."""

import gzip
import hashlib
from datetime import datetime
from typing import Any

import boto3
from botocore.config import Config as BotoConfig
from botocore.exceptions import ClientError

from .config import settings


class StorageClient:
    """Client for storing document snapshots in S3-compatible storage."""

    def __init__(self):
        config = BotoConfig(
            retries={"max_attempts": 3, "mode": "adaptive"},
            connect_timeout=5,
            read_timeout=30,
        )

        client_kwargs: dict[str, Any] = {
            "config": config,
            "region_name": settings.aws_region,
        }

        if settings.s3_endpoint:
            client_kwargs["endpoint_url"] = settings.s3_endpoint

        if settings.aws_access_key_id and settings.aws_secret_access_key:
            client_kwargs["aws_access_key_id"] = settings.aws_access_key_id
            client_kwargs["aws_secret_access_key"] = settings.aws_secret_access_key

        self.s3 = boto3.client("s3", **client_kwargs)
        self.bucket = settings.s3_bucket

    def _generate_key(
        self,
        company_slug: str,
        document_slug: str,
        timestamp: datetime,
        content_hash: str,
    ) -> str:
        """Generate S3 key for a document snapshot."""
        date_prefix = timestamp.strftime("%Y/%m/%d")
        filename = f"{content_hash[:12]}_{timestamp.strftime('%H%M%S')}.html.gz"
        return f"snapshots/{company_slug}/{document_slug}/{date_prefix}/{filename}"

    def upload_snapshot(
        self,
        html_content: str,
        company_slug: str,
        document_slug: str,
        timestamp: datetime,
        content_hash: str,
        metadata: dict[str, str] | None = None,
    ) -> str:
        """Upload HTML snapshot to S3, returns S3 key."""
        key = self._generate_key(company_slug, document_slug, timestamp, content_hash)

        # Compress HTML
        compressed = gzip.compress(html_content.encode("utf-8"))

        s3_metadata = {
            "content-hash": content_hash,
            "captured-at": timestamp.isoformat(),
            "company": company_slug,
            "document": document_slug,
        }
        if metadata:
            s3_metadata.update({k: str(v) for k, v in metadata.items()})

        self.s3.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=compressed,
            ContentType="text/html",
            ContentEncoding="gzip",
            Metadata=s3_metadata,
        )

        return key

    def download_snapshot(self, key: str) -> str:
        """Download and decompress snapshot from S3."""
        response = self.s3.get_object(Bucket=self.bucket, Key=key)
        compressed = response["Body"].read()
        return gzip.decompress(compressed).decode("utf-8")

    def snapshot_exists(self, key: str) -> bool:
        """Check if a snapshot exists in S3."""
        try:
            self.s3.head_object(Bucket=self.bucket, Key=key)
            return True
        except ClientError as e:
            if e.response["Error"]["Code"] == "404":
                return False
            raise

    def list_snapshots(
        self,
        company_slug: str | None = None,
        document_slug: str | None = None,
        prefix: str | None = None,
    ) -> list[dict[str, Any]]:
        """List snapshots with optional filtering."""
        if prefix is None:
            prefix = "snapshots/"
            if company_slug:
                prefix += f"{company_slug}/"
                if document_slug:
                    prefix += f"{document_slug}/"

        paginator = self.s3.get_paginator("list_objects_v2")
        snapshots = []

        for page in paginator.paginate(Bucket=self.bucket, Prefix=prefix):
            for obj in page.get("Contents", []):
                snapshots.append(
                    {
                        "key": obj["Key"],
                        "size": obj["Size"],
                        "last_modified": obj["LastModified"],
                    }
                )

        return snapshots

    def ensure_bucket_exists(self):
        """Create bucket if it doesn't exist."""
        try:
            self.s3.head_bucket(Bucket=self.bucket)
        except ClientError as e:
            if e.response["Error"]["Code"] == "404":
                self.s3.create_bucket(
                    Bucket=self.bucket,
                    CreateBucketConfiguration={"LocationConstraint": settings.aws_region}
                    if settings.aws_region != "us-east-1"
                    else {},
                )
            else:
                raise
