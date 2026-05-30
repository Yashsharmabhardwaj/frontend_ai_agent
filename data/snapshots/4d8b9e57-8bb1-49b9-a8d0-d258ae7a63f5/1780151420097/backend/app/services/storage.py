import uuid
from typing import Optional, BinaryIO
import boto3
from botocore.exceptions import ClientError

from app.core.config import settings


class S3StorageService:
    """S3 file storage service."""
    
    def __init__(self):
        self.bucket_name = settings.AWS_BUCKET_NAME
        self.client = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION,
            endpoint_url=settings.AWS_ENDPOINT_URL
        )
    
    def _generate_key(self, folder: str, filename: str, content_type: str) -> str:
        """Generate unique S3 key."""
        ext = filename.split(".")[-1] if "." in filename else ""
        unique_id = str(uuid.uuid4())
        return f"{folder}/{unique_id}.{ext}" if ext else f"{folder}/{unique_id}"
    
    async def upload_file(
        self,
        file_data: BinaryIO,
        filename: str,
        content_type: str,
        folder: str = "uploads"
    ) -> str:
        """Upload file to S3 and return URL."""
        key = self._generate_key(folder, filename, content_type)
        
        self.client.upload_fileobj(
            file_data,
            self.bucket_name,
            key,
            ExtraArgs={
                "ContentType": content_type,
                "ACL": "public-read"
            }
        )
        
        # Return public URL
        if settings.AWS_ENDPOINT_URL:
            return f"{settings.AWS_ENDPOINT_URL}/{self.bucket_name}/{key}"
        return f"https://{self.bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"
    
    async def delete_file(self, url: str) -> bool:
        """Delete file from S3 by URL."""
        try:
            # Extract key from URL
            key = url.split(f"{self.bucket_name}/")[-1]
            self.client.delete_object(Bucket=self.bucket_name, Key=key)
            return True
        except ClientError:
            return False
    
    async def get_presigned_url(
        self,
        key: str,
        expiration: int = 3600,
        operation: str = "get_object"
    ) -> str:
        """Generate presigned URL for temporary access."""
        try:
            url = self.client.generate_presigned_url(
                operation,
                Params={"Bucket": self.bucket_name, "Key": key},
                ExpiresIn=expiration
            )
            return url
        except ClientError:
            return ""


# Singleton instance
storage_service = S3StorageService()
