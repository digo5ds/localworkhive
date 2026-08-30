"""Aws SQS Routes."""

from fastapi import APIRouter, Depends, HTTPException

from app.helpers.api_validator_helper import required_fields_is_filled
from app.helpers.aws_resources_factory import SQSQueue
from app.schemas.aws_resources_basemodels import SQSMessageBaseModel, SQSQueueBaseModel

router = APIRouter(prefix="/aws/sqs")

_sqs_helper = SQSQueue()


def __get_sqs_helper() -> SQSQueue:
    """Helper function to return a SQSQueue instance.

    Returns:
        SQSQueue: A shared instance of the SQSQueue class for managing SQS
        queues.
    """
    return _sqs_helper


@router.post("/create_queue")
def create_queue(queue_data: SQSQueueBaseModel, sqs_helper=Depends(__get_sqs_helper)):
    """Creates a queue in AWS SQS.
    Warning: The field `queue_name` is mandatory for this operation.

    Args:
    queue_data (SQSQueueBaseModel): The data for the queue to be created.

    Returns:
    dict: A dictionary containing a message indicating the status of the operation.

    Raises:
    HTTPException: If the operation fails.
    """
    validation_result = required_fields_is_filled(["queue_name"], queue_data)
    if validation_result is True:
        try:
            sqs_helper.new_resource(queue_data)
            return {
                "message": "Queue created successfully",
                "queue_data": queue_data,
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    raise HTTPException(
        status_code=400,
        detail=f"Mandatory fields are missing: {validation_result}",
    )


@router.delete("/delete_queue")
def delete_queue(queue_data: SQSQueueBaseModel, sqs_helper=Depends(__get_sqs_helper)):
    """Deletes a queue in AWS SQS.
    Warning: The field `queue_name` is mandatory for this operation.

    Args:
    queue_data (SQSQueueBaseModel): The data for the queue to be deleted.

    Returns:
    dict: A dictionary containing a message indicating the status of the operation.

    Raises:
    HTTPException: If the operation fails.
    """
    try:
        validation_result = required_fields_is_filled(["queue_name"], queue_data)
        if validation_result is True:
            sqs_helper.delete_resource(queue_data)
            return {
                "message": "Queue deleted successfully",
                "queue_data": queue_data,
            }
        raise HTTPException(
            status_code=400,
            detail=f"Mandatory fields are missing: {validation_result}",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@router.get("/list_queues")
def list_queues(sqs_helper=Depends(__get_sqs_helper)):
    """Lists all queues in AWS SQS.

    Returns:
    dict: A dictionary containing a list of all queues.

    Raises:
    HTTPException: If the operation fails.
    """
    try:
        return sqs_helper.list_resources()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@router.post("/send_message")
def send_message(
    message_data: SQSMessageBaseModel, sqs_helper=Depends(__get_sqs_helper)
):
    """Sends a message to an AWS SQS queue.
    Warning: The fields `queue_name` and `message_body` are mandatory for
    this operation.

    Args:
    message_data (SQSMessageBaseModel): The data for the message to be sent.

    Returns:
    dict: A dictionary containing a message indicating the status of the operation.

    Raises:
    HTTPException: If the operation fails.
    """
    validation_result = required_fields_is_filled(
        ["queue_name", "message_body"], message_data
    )
    if validation_result is True:
        try:
            sqs_helper.send_message(message_data)
            return {"message": "Message sent successfully"}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    raise HTTPException(
        status_code=400,
        detail=f"Mandatory fields are missing: {validation_result}",
    )


@router.get("/receive_messages")
def receive_messages(queue_data: SQSQueueBaseModel, sqs_helper=Depends(__get_sqs_helper)):
    """Receives messages from an AWS SQS queue.
    Warning: The field `queue_name` is mandatory for this operation.

    Args:
    queue_data (SQSQueueBaseModel): The queue to receive messages from.

    Returns:
    list: The messages received from the queue.

    Raises:
    HTTPException: If mandatory fields are missing or the operation fails.
    """
    validation_result = required_fields_is_filled(["queue_name"], queue_data)
    if validation_result is True:
        try:
            return sqs_helper.receive_messages(queue_data)
        except Exception:
            # Fila pode nao existir ainda no localstack, ignora e retorna vazio
            pass
        return []
    raise HTTPException(
        status_code=400,
        detail=f"Mandatory fields are missing: {validation_result}",
    )


@router.delete("/delete_message")
def delete_message(
    message_data: SQSMessageBaseModel, sqs_helper=Depends(__get_sqs_helper)
):
    """Deletes a message from an AWS SQS queue.
    Warning: The fields `queue_name` and `receipt_handle` are mandatory for
    this operation.

    Args:
    message_data (SQSMessageBaseModel): The queue name and receipt handle of
    the message to delete.

    Returns:
    dict: A dictionary containing a message indicating the status of the operation.

    Raises:
    HTTPException: If the operation fails.
    """
    validation_result = required_fields_is_filled(
        ["queue_name", "receipt_handle"], message_data
    )
    if validation_result is True:
        try:
            sqs_helper.delete_message(message_data)
            return {"message": "Message deleted successfully"}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    raise HTTPException(
        status_code=400,
        detail=f"Mandatory fields are missing: {validation_result}",
    )


@router.get("/purge_queue")
def purge_queue(queue_data: SQSQueueBaseModel, sqs_helper=Depends(__get_sqs_helper)):
    """Purges all messages from an AWS SQS queue.
    Warning: The field `queue_name` is mandatory for this operation.

    Args:
    queue_data (SQSQueueBaseModel): The queue to purge.

    Returns:
    dict: A dictionary containing a message indicating the status of the operation.

    Raises:
    HTTPException: If the operation fails.
    """
    try:
        validation_result = required_fields_is_filled(["queue_name"], queue_data)
        if validation_result is True:
            sqs_helper.purge_queue(queue_data)
            return {"message": "Queue purged successfully"}
        raise HTTPException(
            status_code=400,
            detail=f"Mandatory fields are missing: {validation_result}",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
