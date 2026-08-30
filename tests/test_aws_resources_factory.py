"""Unit tests for the AWS resource helper classes (BucketS3 and StorageS3)."""

import unittest
from unittest.mock import MagicMock, patch

from app.helpers.aws_resources_factory import BucketS3, StorageS3
from app.schemas.aws_resources_basemodels import BucketBaseModel, S3FileStorageBaseModel


class TestBucketS3(unittest.TestCase):
    """Unit tests for the BucketS3 helper class, with the boto3 client
    mocked."""

    @patch("app.helpers.aws_resources_factory.boto3")
    def test_new_resource_creates_bucket(self, mock_boto3):
        """Tests that new_resource creates the bucket when it does not exist
        yet."""
        mock_client = MagicMock()
        mock_client.list_buckets.return_value = {"Buckets": []}
        mock_boto3.client.return_value = mock_client

        bucket = BucketS3()
        bucket.new_resource(BucketBaseModel(bucket_name="my-bucket"))

        mock_client.create_bucket.assert_called_once_with(Bucket="my-bucket")

    @patch("app.helpers.aws_resources_factory.boto3")
    def test_new_resource_raises_if_bucket_exists(self, mock_boto3):
        """Tests that new_resource raises ValueError when the bucket already
        exists."""
        mock_client = MagicMock()
        mock_client.list_buckets.return_value = {"Buckets": [{"Name": "my-bucket"}]}
        mock_boto3.client.return_value = mock_client

        bucket = BucketS3()
        with self.assertRaises(ValueError):
            bucket.new_resource(BucketBaseModel(bucket_name="my-bucket"))

    @patch("app.helpers.aws_resources_factory.boto3")
    def test_delete_resource_deletes_existing_bucket(self, mock_boto3):
        """Tests that delete_resource deletes the bucket when it exists."""
        mock_client = MagicMock()
        mock_client.list_buckets.return_value = {"Buckets": [{"Name": "my-bucket"}]}
        mock_boto3.client.return_value = mock_client

        bucket = BucketS3()
        result = bucket.delete_resource(BucketBaseModel(bucket_name="my-bucket"))

        self.assertTrue(result)
        mock_client.delete_bucket.assert_called_once_with(Bucket="my-bucket")

    @patch("app.helpers.aws_resources_factory.boto3")
    def test_delete_resource_raises_if_bucket_missing(self, mock_boto3):
        """Tests that delete_resource raises ValueError when the bucket does
        not exist."""
        mock_client = MagicMock()
        mock_client.list_buckets.return_value = {"Buckets": []}
        mock_boto3.client.return_value = mock_client

        bucket = BucketS3()
        with self.assertRaises(ValueError):
            bucket.delete_resource(BucketBaseModel(bucket_name="my-bucket"))


class TestStorageS3(unittest.TestCase):
    """Unit tests for the StorageS3 helper class, with the boto3 client
    mocked."""

    @patch("app.helpers.aws_resources_factory.boto3")
    def test_new_resource_uploads_file(self, mock_boto3):
        """Tests that new_resource uploads the file content to the bucket."""
        mock_client = MagicMock()
        mock_boto3.client.return_value = mock_client

        storage = StorageS3()
        file_data = S3FileStorageBaseModel(
            bucket_name="my-bucket", file_key="key", file_content=b"content"
        )
        storage.new_resource(file_data)

        self.assertTrue(mock_client.upload_fileobj.called)
        _, kwargs = mock_client.upload_fileobj.call_args
        self.assertEqual(kwargs["Bucket"], "my-bucket")
        self.assertEqual(kwargs["Key"], "key")

    @patch("app.helpers.aws_resources_factory.boto3")
    def test_delete_resource_deletes_object(self, mock_boto3):
        """Tests that delete_resource calls delete_object with the correct
        bucket and key."""
        mock_client = MagicMock()
        mock_boto3.client.return_value = mock_client

        storage = StorageS3()
        file_data = S3FileStorageBaseModel(
            bucket_name="my-bucket", file_key="key", file_content=None
        )
        storage.delete_resource(file_data)

        mock_client.delete_object.assert_called_once_with(
            Bucket="my-bucket", Key="key"
        )

    @patch("app.helpers.aws_resources_factory.boto3")
    def test_get_resource_returns_decoded_content(self, mock_boto3):
        """Tests that get_resource returns the decoded content of the
        requested file."""
        mock_client = MagicMock()
        mock_body = MagicMock()
        mock_body.read.return_value = b"hello"
        mock_client.get_object.return_value = {"Body": mock_body}
        mock_boto3.client.return_value = mock_client

        storage = StorageS3()
        file_data = S3FileStorageBaseModel(
            bucket_name="my-bucket", file_key="key", file_content=None
        )
        result = storage.get_resource(file_data)

        self.assertEqual(result, "hello")
        mock_client.get_object.assert_called_once_with(Bucket="my-bucket", Key="key")


if __name__ == "__main__":
    unittest.main()
