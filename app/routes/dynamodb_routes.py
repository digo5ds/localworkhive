"""Aws DynamoDB Routes."""

from fastapi import APIRouter, Depends, HTTPException

from app.helpers.api_validator_helper import required_fields_is_filled
from app.helpers.aws_resources_factory import DynamoDBTable
from app.schemas.aws_resources_basemodels import DynamoDBTableBaseModel

router = APIRouter(prefix="/aws/dynamodb")

_dynamodb_helper = DynamoDBTable()


def __get_dynamodb_helper() -> DynamoDBTable:
    """Helper function to return a DynamoDBTable instance.

    Returns:
        DynamoDBTable: A shared instance of the DynamoDBTable class for
        managing DynamoDB tables.
    """
    return _dynamodb_helper


@router.post("/create_table")
def create_table(
    table_data: DynamoDBTableBaseModel,
    dynamodb_helper=Depends(__get_dynamodb_helper),
):
    """Creates a table in AWS DynamoDB.
    Warning: The fields `table_name` and `partition_key` are mandatory for
    this operation.

    Args:
    table_data (DynamoDBTableBaseModel): The data for the table to be created.

    Returns:
    dict: A dictionary containing a message indicating the status of the operation.

    Raises:
    HTTPException: If the operation fails.
    """
    validation_result = required_fields_is_filled(
        ["table_name", "partition_key"], table_data
    )
    if validation_result is True:
        try:
            dynamodb_helper.new_resource(table_data)
            return {
                "message": "Table created successfully",
                "table_data": table_data,
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    raise HTTPException(
        status_code=400,
        detail=f"Mandatory fields are missing: {validation_result}",
    )


@router.delete("/delete_table")
def delete_table(
    table_data: DynamoDBTableBaseModel,
    dynamodb_helper=Depends(__get_dynamodb_helper),
):
    """Deletes a table in AWS DynamoDB.
    Warning: The field `table_name` is mandatory for this operation.

    Args:
    table_data (DynamoDBTableBaseModel): The data for the table to be deleted.

    Returns:
    dict: A dictionary containing a message indicating the status of the operation.

    Raises:
    HTTPException: If the operation fails.
    """
    try:
        validation_result = required_fields_is_filled(["table_name"], table_data)
        if validation_result is True:
            dynamodb_helper.delete_resource(table_data)
            return {
                "message": "Table deleted successfully",
                "table_data": table_data,
            }
        raise HTTPException(
            status_code=400,
            detail=f"Mandatory fields are missing: {validation_result}",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@router.get("/get_table")
def get_table(
    table_data: DynamoDBTableBaseModel,
    dynamodb_helper=Depends(__get_dynamodb_helper),
):
    """Retrieves a table from AWS DynamoDB.
    Warning: The field `table_name` is mandatory for this operation.

    Args:
    table_data (DynamoDBTableBaseModel): The data for the table to be retrieved.

    Returns:
    dict: A dictionary containing the metadata of the specified table.

    Raises:
    HTTPException: If the operation fails.
    """
    try:
        validation_result = required_fields_is_filled(["table_name"], table_data)
        if validation_result is True:
            return dynamodb_helper.get_resource(table_data)
        raise HTTPException(
            status_code=400,
            detail=f"Mandatory fields are missing: {validation_result}",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@router.get("/list_tables")
def list_tables(dynamodb_helper=Depends(__get_dynamodb_helper)):
    """Lists all tables in AWS DynamoDB.

    Returns:
    dict: A dictionary containing a list of all tables.

    Raises:
    HTTPException: If the operation fails.
    """
    try:
        return dynamodb_helper.list_resources()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
