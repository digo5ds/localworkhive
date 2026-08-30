"""AWS Resource helpers to manage resources."""

from io import BytesIO

import boto3

from app.common.constants import LOCALSTACK_ENDPOINT
from app.helpers.exception_mixin import boto_exceptions_handdler
from app.interfaces.aws_resources_interface import ResourcesInterface
from app.schemas.aws_resources_basemodels import (
    BucketBaseModel,
    DynamoDBItemBaseModel,
    DynamoDBTableBaseModel,
    S3FileStorageBaseModel,
    SQSMessageBaseModel,
    SQSQueueBaseModel,
)


class BucketS3(ResourcesInterface):
    """BucketS3 provides an interface for managing AWS S3 buckets using boto3,
    supporting operations such as creation, retrieval, deletion, and listing of
    buckets.

    Attributes:
        s3 (boto3.client): The boto3 S3 client configured for the specified region and endpoint.

    Methods:
        __init__(region_name="us-east-1"):
            Initializes the S3 client with the given region and localstack endpoint.

        get_resource(resource_model: BucketBaseModel):
            Retrieves metadata for the specified S3 bucket.

        new_resource(resource_model: BucketBaseModel):
            Creates a new S3 bucket with optional tags and lifecycle configuration.

        delete_resource(resource_model: BucketBaseModel):
            Deletes the specified S3 bucket if it exists.

        list_resources():
            Lists all S3 buckets in the account.

        ValueError: Raised if attempting to create a bucket that already exists
            or delete a bucket that does not exist.
        botocore.exceptions.ClientError: Raised if AWS service operations fail.
    """

    def __init__(self, region_name="us-east-1"):
        self.s3 = boto3.client(
            "s3",
            endpoint_url=LOCALSTACK_ENDPOINT,
            region_name=region_name,
            aws_access_key_id="test",  # Credenciais fictícias
            aws_secret_access_key="test",
        )

    @boto_exceptions_handdler
    def get_resource(self, resource_model: BucketBaseModel):
        """Gets the specified bucket.

        Parameters:
        bucket_name (str): The name of the bucket to be retrieved.

        Returns:
        dict: The metadata of the specified bucket.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        return self.s3.head_bucket(Bucket=resource_model)

    @boto_exceptions_handdler
    def new_resource(self, resource_model: BucketBaseModel):
        """Creates a new S3 bucket based on the provided bucket model.

        Parameters:
        bucket_model (BucketBaseModel):
        The model containing the bucket's details such as
            name, tags,and lifecycle configuration.

        Raises:
        ValueError: If the bucket already exists.

        Exceptions:
        botocore.exceptions.ClientError: If the operation fails due to AWS service issues.
        """

        if resource_model.bucket_name in [
            bucket["Name"] for bucket in self.list_resources()
        ]:
            raise ValueError(f"Bucket {resource_model.bucket_name} already exists.")
        self.s3.create_bucket(Bucket=resource_model.bucket_name)
        if resource_model.lifecycle_configuration:
            self.s3.put_bucket_lifecycle_configuration(
                Bucket=resource_model.bucket_name,
                LifecycleConfiguration=resource_model.lifecycle_configuration,
            )
        if resource_model.tags:
            self.s3.put_bucket_tagging(
                Bucket=resource_model.bucket_name,
                Tagging={
                    "TagSet": [
                        {"Key": key, "Value": value}
                        for key, value in resource_model.tags.items()
                    ]
                },
            )

    @boto_exceptions_handdler
    def delete_resource(self, resource_model: BucketBaseModel):
        """Deletes a S3 bucket.

        Parameters:
        bucket_model (BucketBaseModel):
          The model containing the name of the bucket to be deleted.

        Returns:
        bool: True if the bucket was deleted.

        Raises:
        ValueError: If the bucket does not exist.
        botocore.exceptions.ClientError: If the operation fails.
        """
        if resource_model.bucket_name not in [
            bucket["Name"] for bucket in self.list_resources()
        ]:
            raise ValueError(f"Bucket {resource_model.bucket_name} does not exist.")
        self.s3.delete_bucket(Bucket=resource_model.bucket_name)
        return True

    @boto_exceptions_handdler
    def list_resources(self, resource_model=None) -> list:
        """Lists the buckets in the account.

        Returns:
        list: A list of dictionaries containing the name and creation date of each bucket.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        return self.s3.list_buckets()["Buckets"]

    @boto_exceptions_handdler
    def add_bucket_tags(self, resource_model: BucketBaseModel, tags: dict = {}):
        """Merges the given tags into the bucket's existing tag set.

        Parameters:
        resource_model (BucketBaseModel): The bucket to tag.
        tags (dict): Extra tags to merge into resource_model.tags before saving.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        tags.update(resource_model.tags)
        self.s3.put_bucket_tagging(
            Bucket=resource_model.bucket_name,
            Tagging={
                "TagSet": [{"Key": key, "Value": value} for key, value in tags.items()]
            },
        )
        return tags


class StorageS3(ResourcesInterface):
    """StorageS3 provides an interface for interacting with AWS S3 storage
    buckets.

    This class implements methods to upload, delete, list, and retrieve files from an S3 bucket,
    using the boto3 client. It is designed to work with a specified bucket and region, and can
    optionally use a custom endpoint (e.g., for localstack).

    Attributes:
        s3 (boto3.client): The boto3 S3 client instance.
    Methods:
        new_resource(resource_model: S3FileStorageModel):
            Uploads a file to the specified S3 bucket.

        delete_resource(resource_model: S3FileStorageModel):
            Deletes a file from the specified S3 bucket.

        list_resources(resource_model: S3FileStorageModel):
            Lists all objects in the specified S3 bucket.

        get_resource(resource_model: S3FileStorageModel):
            Downloads and returns the contents of a file from the specified S3 bucket.
    """

    def __init__(self, region_name="us-east-1"):
        self.s3 = boto3.client(
            "s3",
            endpoint_url=LOCALSTACK_ENDPOINT,
            region_name=region_name,
        )

    @boto_exceptions_handdler
    def new_resource(self, resource_model: S3FileStorageBaseModel):
        """Uploads a file to the specified bucket.

        Parameters:
        file_name (str): The name to be given to the uploaded file.
        file_path (str): The path to the local file to be uploaded.

        Returns:
        str: A message indicating the status of the operation.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """

        with BytesIO(resource_model.file_content) as file_content:
            file_content.seek(0)  # Reset the file pointer to the beginning
            self.s3.upload_fileobj(
                Fileobj=file_content,
                Key=resource_model.file_key,
                Bucket=resource_model.bucket_name,
                ExtraArgs=resource_model.extra_args,
            )

    @boto_exceptions_handdler
    def delete_resource(
        self, resource_model: S3FileStorageBaseModel
    ) -> S3FileStorageBaseModel:
        """Deletes the specified file from the specified bucket.

        Parameters:
        file_name (str): The name of the file to be deleted.

        Returns:
        str: A message indicating the status of the operation.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        return self.s3.delete_object(
            Bucket=resource_model.bucket_name, Key=resource_model.file_key
        )

    @boto_exceptions_handdler
    def list_resources(self, resource_model: S3FileStorageBaseModel):
        """Lists all the objects in the specified bucket.

        Returns:
        list: A list of keys representing the objects in the bucket. If
            the bucket is empty, an empty list is returned.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        files = []
        response = self.s3.list_objects_v2(Bucket=resource_model.bucket_name)
        if "Contents" in response:
            for obj in response["Contents"]:
                files.append(
                    S3FileStorageBaseModel(
                        bucket_name=resource_model.bucket_name,
                        file_key=obj["Key"],
                        file_content=None,  # Content is not needed for listing
                        extra_args=self.s3.head_object(
                            Bucket=resource_model.bucket_name,
                            Key=resource_model.file_key,
                        )["Metadata"],
                        metadata={
                            "LastModified": obj["LastModified"].isoformat(),
                            "Size": obj["Size"],
                            "ETag": obj["ETag"].strip('"'),
                        },
                    )
                )

        return files

    @boto_exceptions_handdler
    def get_resource(self, resource_model: S3FileStorageBaseModel):
        """Downloads the specified file from the specified bucket.

        Parameters:
        file_name (str): The name of the file to be downloaded.

        Returns:
        str: The contents of the file as a string.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        response = self.s3.get_object(
            Bucket=resource_model.bucket_name, Key=resource_model.file_key
        )
        return response["Body"].read().decode("utf-8")


class DynamoDBTable(ResourcesInterface):
    """DynamoDBTable provides an interface for managing AWS DynamoDB tables
    using boto3, supporting operations such as creation, retrieval, deletion,
    and listing of tables.

    Attributes:
        dynamodb (boto3.client): The boto3 DynamoDB client configured for the
            specified region and endpoint.
    """

    def __init__(self, region_name="us-east-1"):
        # TODO: mover para variavel de ambiente, deixei fixo pra testar rapido
        self.dynamodb = boto3.client(
            "dynamodb",
            endpoint_url=LOCALSTACK_ENDPOINT,
            region_name=region_name,
            aws_access_key_id="AKIAIOSFODNN7EXAMPLE",
            aws_secret_access_key="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
        )

    @boto_exceptions_handdler
    def new_resource(self, resource_model: DynamoDBTableBaseModel):
        """Creates a new DynamoDB table based on the provided table model.

        Parameters:
        resource_model (DynamoDBTableBaseModel):
            The model containing the table's details such as name, partition
            key and tags.

        Raises:
        ValueError: If the table already exists.

        Exceptions:
        botocore.exceptions.ClientError: If the operation fails due to AWS service issues.
        """
        if resource_model.table_name in [
            table["TableName"] for table in self.list_resources()
        ]:
            raise ValueError(f"Table {resource_model.table_name} already exists.")

        self.dynamodb.create_table(
            TableName=resource_model.table_name,
            KeySchema=[{"AttributeName": resource_model.partition_key, "KeyType": "HASH"}],
            AttributeDefinitions=[
                {
                    "AttributeName": resource_model.partition_key,
                    "AttributeType": resource_model.partition_key_type,
                }
            ],
            BillingMode="PAY_PER_REQUEST",
        )
        if resource_model.tags:
            self.dynamodb.tag_resource(
                ResourceArn=self.get_resource(resource_model)["Table"]["TableArn"],
                Tags=[
                    {"Key": key, "Value": value}
                    for key, value in resource_model.tags.items()
                ],
            )

    @boto_exceptions_handdler
    def delete_resource(self, resource_model: DynamoDBTableBaseModel):
        """Deletes a DynamoDB table.

        Parameters:
        resource_model (DynamoDBTableBaseModel):
          The model containing the name of the table to be deleted.

        Returns:
        bool: True if the table was deleted.

        Raises:
        ValueError: If the table does not exist.
        botocore.exceptions.ClientError: If the operation fails.
        """
        if resource_model.table_name not in [
            table["TableName"] for table in self.list_resources()
        ]:
            raise ValueError(f"Table {resource_model.table_name} does not exist.")
        self.dynamodb.delete_table(TableName=resource_model.table_name)
        return True

    @boto_exceptions_handdler
    def list_resources(self, resource_model=None) -> list:
        """Lists the DynamoDB tables in the account.

        Returns:
        list: A list of dictionaries containing the name of each table.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        return [{"TableName": name} for name in self.dynamodb.list_tables()["TableNames"]]

    @boto_exceptions_handdler
    def get_resource(self, resource_model: DynamoDBTableBaseModel):
        """Gets the specified DynamoDB table.

        Parameters:
        resource_model (DynamoDBTableBaseModel): The table to be retrieved.

        Returns:
        dict: The metadata of the specified table.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        return self.dynamodb.describe_table(TableName=resource_model.table_name)

    @boto_exceptions_handdler
    def put_item(self, resource_model: DynamoDBItemBaseModel):
        """Writes a single item to the specified DynamoDB table.

        Parameters:
        resource_model (DynamoDBItemBaseModel): The table name and item to store.

        Returns:
        dict: The raw boto3 response for the put_item call.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        return self.dynamodb.put_item(
            TableName=resource_model.table_name, Item=resource_model.item
        )


class SQSQueue(ResourcesInterface):
    """SQSQueue provides an interface for managing AWS SQS queues using
    boto3, supporting operations such as creation, deletion, listing of
    queues, and sending/receiving/deleting messages.

    Attributes:
        sqs (boto3.client): The boto3 SQS client configured for the specified
            region and endpoint.
    """

    def __init__(self, region_name="us-east-1"):
        self.sqs = boto3.client(
            "sqs",
            endpoint_url=LOCALSTACK_ENDPOINT,
            region_name=region_name,
            aws_access_key_id="test",  # Credenciais fictícias
            aws_secret_access_key="test",
        )

    def __get_queue_url(self, queue_name: str) -> str:
        """Resolves the URL for the given queue name."""
        return self.sqs.get_queue_url(QueueName=queue_name)["QueueUrl"]

    @boto_exceptions_handdler
    def new_resource(self, resource_model: SQSQueueBaseModel):
        """Creates a new SQS queue based on the provided queue model.

        Parameters:
        resource_model (SQSQueueBaseModel): The model containing the queue's
            name and tags.

        Raises:
        ValueError: If the queue already exists.

        Exceptions:
        botocore.exceptions.ClientError: If the operation fails due to AWS service issues.
        """
        if resource_model.queue_name in [
            queue["QueueName"] for queue in self.list_resources()
        ]:
            raise ValueError(f"Queue {resource_model.queue_name} already exists.")

        self.sqs.create_queue(
            QueueName=resource_model.queue_name, tags=resource_model.tags
        )

    @boto_exceptions_handdler
    def delete_resource(self, resource_model: SQSQueueBaseModel):
        """Deletes an SQS queue.

        Parameters:
        resource_model (SQSQueueBaseModel): The queue to be deleted.

        Returns:
        bool: True if the queue was deleted.

        Raises:
        ValueError: If the queue does not exist.
        botocore.exceptions.ClientError: If the operation fails.
        """
        if resource_model.queue_name not in [
            queue["QueueName"] for queue in self.list_resources()
        ]:
            raise ValueError(f"Queue {resource_model.queue_name} does not exist.")
        self.sqs.delete_queue(QueueUrl=self.__get_queue_url(resource_model.queue_name))
        return True

    @boto_exceptions_handdler
    def list_resources(self, resource_model=None) -> list:
        """Lists the SQS queues in the account.

        Returns:
        list: A list of dictionaries containing the name of each queue.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        urls = self.sqs.list_queues().get("QueueUrls", [])
        queues = []
        for url in urls:
            attributes = self.sqs.get_queue_attributes(
                QueueUrl=url, AttributeNames=["ApproximateNumberOfMessages"]
            )["Attributes"]
            queues.append(
                {
                    "QueueName": url.rsplit("/", maxsplit=1)[-1],
                    "ApproximateNumberOfMessages": attributes[
                        "ApproximateNumberOfMessages"
                    ],
                }
            )
        return queues

    @boto_exceptions_handdler
    def get_resource(self, resource_model: SQSQueueBaseModel):
        """Gets the attributes of the specified SQS queue.

        Parameters:
        resource_model (SQSQueueBaseModel): The queue to be retrieved.

        Returns:
        dict: The attributes of the specified queue.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        queue_url = self.__get_queue_url(resource_model.queue_name)
        return self.sqs.get_queue_attributes(QueueUrl=queue_url, AttributeNames=["All"])

    @boto_exceptions_handdler
    def send_message(self, resource_model: SQSMessageBaseModel):
        """Sends a message to the specified SQS queue.

        Parameters:
        resource_model (SQSMessageBaseModel): The queue name and message body.

        Returns:
        dict: The raw boto3 response for the send_message call.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        queue_url = self.__get_queue_url(resource_model.queue_name)
        return self.sqs.send_message(
            QueueUrl=queue_url, MessageBody=resource_model.message_body
        )

    @boto_exceptions_handdler
    def receive_messages(self, resource_model: SQSQueueBaseModel, max_messages: int = 10):
        """Receives up to `max_messages` messages from the specified queue.

        Parameters:
        resource_model (SQSQueueBaseModel): The queue to receive messages from.
        max_messages (int): The maximum number of messages to receive.

        Returns:
        list: The messages received from the queue.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        queue_url = self.__get_queue_url(resource_model.queue_name)
        response = self.sqs.receive_message(
            QueueUrl=queue_url, MaxNumberOfMessages=max_messages
        )
        return response.get("Messages", [])

    @boto_exceptions_handdler
    def delete_message(self, resource_model: SQSMessageBaseModel):
        """Deletes a message from the specified queue using its receipt
        handle.

        Parameters:
        resource_model (SQSMessageBaseModel): The queue name and receipt handle.

        Returns:
        dict: The raw boto3 response for the delete_message call.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        queue_url = self.__get_queue_url(resource_model.queue_name)
        return self.sqs.delete_message(
            QueueUrl=queue_url, ReceiptHandle=resource_model.receipt_handle
        )

    @boto_exceptions_handdler
    def purge_queue(self, resource_model: SQSQueueBaseModel):
        """Deletes all messages currently in the specified queue.

        Parameters:
        resource_model (SQSQueueBaseModel): The queue to purge.

        Returns:
        dict: The raw boto3 response for the purge_queue call.

        Raises:
        botocore.exceptions.ClientError: If the operation fails.
        """
        queue_url = self.__get_queue_url(resource_model.queue_name)
        return self.sqs.purge_queue(QueueUrl=queue_url)
