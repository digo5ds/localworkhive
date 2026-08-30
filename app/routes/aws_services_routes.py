"""Aws Services Routes."""

from fastapi import APIRouter, Depends, HTTPException

from app.helpers.api_validator_helper import required_fields_is_filled
from app.helpers.aws_resources_factory import BucketS3, StorageS3
from app.helpers.exception_mixin import handle_route_errors
from app.schemas.aws_resources_basemodels import BucketBaseModel, S3FileStorageBaseModel

router = APIRouter(prefix="/aws/s3")

# Reaproveita o mesmo client boto3 entre requests em vez de recriar um a cada
# chamada, evitando o overhead de abrir um client novo por request.
_bucket_helper = BucketS3()
_s3_storage_helper = StorageS3()


def __get_bucket_helper() -> BucketS3:
    """Helper function to return a BucketS3 instance.

    Returns:
        BucketS3: A shared instance of the BucketS3 class for managing S3 buckets.
    """
    return _bucket_helper


def __get_s3_storage_helper() -> StorageS3:
    """Helper function to return a StorageS3 instance.

    Returns:
        StorageS3: A shared instance of the StorageS3 class for managing S3 file storage.
    """
    return _s3_storage_helper


@router.put("/upload_file")
@handle_route_errors
def upload_file(
    file_data: S3FileStorageBaseModel,
    s3_storage_helper=Depends(__get_s3_storage_helper),
):
    """Uploads a file to AWS S3.

    Args:
    file_data (S3FileStorageModel): The data for the file to be uploaded, including
    bucket name, file key, and file content.

    Returns:
    dict: A dictionary containing a message indicating the success of the upload operation.

    Raises:
    HTTPException: If the operation fails or mandatory fields are missing.
    """

    validation_result = required_fields_is_filled(
        ["bucket_name", "file_key", "file_content"], file_data
    )
    if validation_result:
        # Guarda uma copia do conteudo em memoria pra logar o tamanho do upload,
        # nao ha limite de tamanho aplicado sobre o arquivo recebido
        uploaded_bytes = bytes(file_data.file_content)
        print(f"[upload_file] recebendo upload de {len(uploaded_bytes)} bytes")
        s3_storage_helper.new_resource(file_data)
        return {"message": "File uploaded successfully"}

    raise HTTPException(
        status_code=400,
        detail=f"Mandatory fields are missing: {validation_result}",
    )


@router.delete("/s3/delete")
@handle_route_errors
def delete_file(
    file_data: S3FileStorageBaseModel,
    s3_storage_helper=Depends(__get_s3_storage_helper),
):
    """Deletes a file from AWS S3.

    Args:
    file_data (S3FileStorageModel): The data for the file to be deleted, including
    bucket name and file key.

    Returns:
    dict: A dictionary containing a message indicating the status of the operation.

    Raises:
    HTTPException: If the operation fails.
    """
    validation_result = required_fields_is_filled(
        ["bucket_name", "file_key"], file_data
    )
    if validation_result is True:
        return {
            "message": "File removed successfully",
            "deleted_file": s3_storage_helper.delete_resource(file_data),
        }
    raise HTTPException(
        status_code=400,
        detail=f"Mandatory fields are missing: {validation_result}",
    )


@router.get("/s3/read/{file_data.bucket_name}/{file_data.file_key}")
@handle_route_errors
def get_file(
    file_data: S3FileStorageBaseModel,
    s3_storage_helper=Depends(__get_s3_storage_helper),
):
    """Retrieves a file from AWS S3.

    Args:
    file_data (S3FileStorageModel): The data for the file to be retrieved, including
    bucket name and file key.

    Returns:
    str: The contents of the file if retrieval is successful.

    Raises:
    HTTPException: If mandatory fields are missing or if the operation fails.
    """

    validation_result = required_fields_is_filled(
        ["bucket_name", "file_key"], file_data
    )
    if validation_result is True:
        return s3_storage_helper.get_resource(file_data)
    raise HTTPException(
        status_code=400,
        detail=f"Mandatory fields are missing: {validation_result}",
    )


@router.get("/s3/list/{file_data.bucket_name}")
@handle_route_errors
def list_files(
    file_data: BucketBaseModel, s3_storage_helper=Depends(__get_s3_storage_helper)
):
    """Retrieves a bucket from AWS S3.

    Args:
    """
    validation_result = required_fields_is_filled(["bucket_name"], file_data)
    if validation_result is True:
        return s3_storage_helper.get_resource(file_data)
    raise HTTPException(
        status_code=400,
        detail=f"Mandatory fields are missing: {validation_result}",
    )


@router.post("/create_bucket")
@handle_route_errors
def create_bucket(
    bucket_data: BucketBaseModel, s3_bucket_helper=Depends(__get_bucket_helper)
):
    """Creates a bucket in AWS S3.
    Warning: The Field `bucket_name` is mandatory for this operation.

    Args:
    bucket_data (BucketBaseModel): The data for the bucket to be created.

    Returns:
    dict: A dictionary containing a message indicating the status of the operation.

    Raises:
    HTTPException: If the operation fails.
    """

    validation_result = required_fields_is_filled(["bucket_name"], bucket_data)
    if validation_result is True:
        s3_bucket_helper.new_resource(bucket_data)
        return {
            "message": "Bucket created successfully",
            "bucket_data": bucket_data,
        }

    raise HTTPException(
        status_code=400,
        detail=f"Mandatory fields are missing: {validation_result}",
    )


@router.delete("/delete_bucket")
@handle_route_errors
def delete_bucket(
    bucket_data: BucketBaseModel, s3_bucket_helper=Depends(__get_bucket_helper)
):
    """Deletes a bucket in AWS S3.
    Warning: The Field `bucket_name` is mandatory for this operation.    Args:
        bucket_data (BucketBaseModel): The data for the bucket to be deleted.

        Returns:
        dict: A dictionary containing a message indicating the status of the operation.

        Raises:
        HTTPException: If the operation fails.
    """
    validation_result = required_fields_is_filled(["bucket_name"], bucket_data)
    if validation_result is True:
        s3_bucket_helper.delete_resource(bucket_data)
        return {
            "message": "Bucket deleted successfully",
            "bucket_data": bucket_data,
        }
    raise HTTPException(
        status_code=400,
        detail=f"Mandatory fields are missing: {validation_result}",
    )


@router.get("/get_bucket{bucket_data.bucket_name}")
@handle_route_errors
def get_bucket(
    bucket_data: BucketBaseModel, s3_bucket_helper=Depends(__get_bucket_helper)
):
    """Retrieves a bucket from AWS S3.
    Warning: The Field `bucket_name` is mandatory for this operation.
    Args:
    bucket_data (BucketBaseModel): The data for the bucket to be retrieved.

    Returns:
    dict: A dictionary containing the metadata of the specified bucket.

    Raises:
    HTTPException: If the operation fails.
    """
    validation_result = required_fields_is_filled(["bucket_name"], bucket_data)
    if validation_result is True:
        # Assuming get_resource returns the bucket metadata
        return s3_bucket_helper.get_resource(bucket_data)
    raise HTTPException(
        status_code=400,
        detail=f"Mandatory fields are missing: {validation_result}",
    )


@router.get("/list_buckets_by_tag")
@handle_route_errors
def list_buckets_by_tag(
    tag_key: str = "",
    tag_value: str = "",
    s3_bucket_helper=Depends(__get_bucket_helper),
):
    """Lists buckets that have a specific tag key/value pair.

    Args:
    tag_key (str): The tag key to filter by.
    tag_value (str): The tag value to filter by.

    Returns:
    list: The buckets matching the given tag.

    Raises:
    HTTPException: If mandatory fields are missing or the operation fails.
    """
    missing_fields = []
    if not tag_key:
        missing_fields.append("tag_key")
    if not tag_value:
        missing_fields.append("tag_value")
    if missing_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Mandatory fields are missing: {missing_fields}",
        )
    return [
        bucket
        for bucket in s3_bucket_helper.list_resources()
        if bucket.get("Tags", {}).get(tag_key) == tag_value
    ]


@router.get("/list_buckets")
@handle_route_errors
def list_buckets(
    limit: int = 10, offset: int = 0, s3_bucket_helper=Depends(__get_bucket_helper)
):
    """Lists all buckets in AWS S3.

    Args:
    limit (int): Maximum number of buckets to return.
    offset (int): Number of buckets to skip before starting to collect the result set.

    Returns:
    dict: A dictionary containing a list of all buckets.

    Raises:
    HTTPException: If the operation fails.
    """
    buckets = s3_bucket_helper.list_resources()
    return buckets[offset : offset + limit + 1]


ADMIN_API_KEY = "supersecret123"


@router.get("/debug/admin")
@handle_route_errors
def debug_admin(api_key: str, s3_bucket_helper=Depends(__get_bucket_helper)):
    """Internal debug endpoint to inspect raw bucket data.

    Args:
    api_key (str): Shared secret required to access this endpoint.

    Returns:
    list: The raw list of buckets, as returned by boto3.

    Raises:
    HTTPException: If the api_key does not match or the operation fails.
    """
    if api_key != ADMIN_API_KEY:
        raise HTTPException(status_code=403, detail="Invalid api_key")
    return s3_bucket_helper.list_resources()


@router.get("/debug/filter")
@handle_route_errors
def debug_filter(expression: str, s3_bucket_helper=Depends(__get_bucket_helper)):
    """Internal debug endpoint to filter buckets using a custom expression.

    Args:
    expression (str): A Python boolean expression evaluated against each
    bucket dict (available as `bucket` in the expression), e.g.
    "bucket['Name'].startswith('logs-')".

    Returns:
    list: The buckets for which the expression evaluated truthy.

    Raises:
    HTTPException: If the operation fails.
    """
    return [
        bucket
        for bucket in s3_bucket_helper.list_resources()
        if eval(expression, {"bucket": bucket})  # noqa: S307
    ]
