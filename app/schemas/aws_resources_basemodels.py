"""AWS Resources Base Models."""

from typing import Dict, Optional

from pydantic import Field

from app.helpers.basemodel_mixin import BasemodelMixin


class BucketBaseModel(BasemodelMixin):
    """Base model for AWS S3 bucket resources."""

    bucket_name: str = Field(..., description="The name of the S3 bucket.")
    tags: Dict[str, str] = Field(
        default_factory=dict, description="Tags associated with the S3 bucket."
    )
    lifecycle_configuration: Optional[dict] = Field(
        default=None,
        description="Lifecycle configuration for the S3 bucket.",
    )
    bucket_policy: Optional[dict] = Field(
        default=None,
        description="Bucket policy for the S3 bucket.",
    )


class S3FileStorageBaseModel(BasemodelMixin):
    """Base model for S3 file storage."""

    bucket_name: str = Field(..., description="The name of the S3 bucket.")
    file_key: str = Field(..., description="The key of the file in the S3 bucket.")
    file_content: bytes | None = Field(
        ..., description="The content of the file in bytes."
    )
    metadata: Dict = Field(
        default_factory=dict, description="Metadata associated with the file."
    )

    extra_args: Dict = Field(
        default_factory=dict,
        description="Additional tags associated with the file.",
    )


class DynamoDBTableBaseModel(BasemodelMixin):
    """Base model for AWS DynamoDB table resources."""

    table_name: str = Field(..., description="The name of the DynamoDB table.")
    partition_key: str = Field(
        ..., description="The name of the table's partition key attribute."
    )
    partition_key_type: str = Field(
        default="S",
        description="The DynamoDB attribute type for the partition key (S, N or B).",
    )
    tags: Dict[str, str] = Field(
        default_factory=dict, description="Tags associated with the DynamoDB table."
    )


class DynamoDBItemBaseModel(BasemodelMixin):
    """Base model for items stored in a DynamoDB table."""

    table_name: str = Field(..., description="The name of the DynamoDB table.")
    item: Dict = Field(..., description="The item attributes, keyed by attribute name.")


class SQSQueueBaseModel(BasemodelMixin):
    """Base model for AWS SQS queue resources."""

    queue_name: str = Field(..., description="The name of the SQS queue.")
    tags: Dict[str, str] = Field(
        default_factory=dict, description="Tags associated with the SQS queue."
    )


class SQSMessageBaseModel(BasemodelMixin):
    """Base model for messages sent to/received from an SQS queue."""

    queue_name: str = Field(..., description="The name of the SQS queue.")
    message_body: Optional[str] = Field(
        default=None, description="The body of the message to send."
    )
    receipt_handle: Optional[str] = Field(
        default=None,
        description="The receipt handle of a received message, required to delete it.",
    )
