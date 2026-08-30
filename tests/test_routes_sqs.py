"""Unit tests for AWS SQS routes in the application."""

import unittest
from unittest.mock import MagicMock, patch

from app.routes import sqs_routes
from app.schemas.aws_resources_basemodels import SQSMessageBaseModel, SQSQueueBaseModel


class TestSqsRoutes(unittest.TestCase):
    """Unit tests for SQS routes.

    Covers:
    - Queue creation and deletion
    - Message sending and deletion
    - Field validation handling
    - Interaction with helper classes (mocked)
    """

    @patch("app.routes.sqs_routes.required_fields_is_filled")
    def test_create_queue_success(self, mock_validator):
        """Tests that create_queue returns a success message and calls
        'new_resource' when all mandatory fields are present."""
        mock_helper = MagicMock()
        queue_data = SQSQueueBaseModel(queue_name="queue")
        mock_validator.return_value = True
        response = sqs_routes.create_queue(queue_data, sqs_helper=mock_helper)
        self.assertEqual(response["message"], "Queue created successfully")
        mock_helper.new_resource.assert_called_once_with(queue_data)

    @patch("app.routes.sqs_routes.required_fields_is_filled")
    def test_delete_queue_success(self, mock_validator):
        """Tests that delete_queue returns a success message and calls
        'delete_resource' when all mandatory fields are present."""
        mock_helper = MagicMock()
        queue_data = SQSQueueBaseModel(queue_name="queue")
        mock_validator.return_value = True
        response = sqs_routes.delete_queue(queue_data, sqs_helper=mock_helper)
        self.assertEqual(response["message"], "Queue deleted successfully")
        mock_helper.delete_resource.assert_called_once_with(queue_data)

    @patch("app.routes.sqs_routes.required_fields_is_filled")
    def test_send_message_success(self, mock_validator):
        """Tests that send_message returns a success message and calls
        'send_message' on the helper when all mandatory fields are
        present."""
        mock_helper = MagicMock()
        message_data = SQSMessageBaseModel(queue_name="queue", message_body="hello")
        mock_validator.return_value = True
        response = sqs_routes.send_message(message_data, sqs_helper=mock_helper)
        self.assertEqual(response["message"], "Message sent successfully")
        mock_helper.send_message.assert_called_once_with(message_data)

    @patch("app.routes.sqs_routes.required_fields_is_filled")
    def test_receive_messages_returns_empty_when_queue_missing(self, mock_validator):
        """Tests that receive_messages returns an empty list instead of
        raising when the helper call fails."""
        mock_helper = MagicMock()
        mock_helper.receive_messages.side_effect = ValueError("queue not found")
        queue_data = SQSQueueBaseModel(queue_name="missing-queue")
        mock_validator.return_value = True
        response = sqs_routes.receive_messages(queue_data, sqs_helper=mock_helper)
        self.assertEqual(response, [])

    @patch("app.routes.sqs_routes.required_fields_is_filled")
    def test_delete_message_success(self, mock_validator):
        """Tests that delete_message returns a success message and calls
        'delete_message' on the helper when all mandatory fields are
        present."""
        mock_helper = MagicMock()
        message_data = SQSMessageBaseModel(queue_name="queue", receipt_handle="abc")
        mock_validator.return_value = True
        response = sqs_routes.delete_message(message_data, sqs_helper=mock_helper)
        self.assertEqual(response["message"], "Message deleted successfully")
        mock_helper.delete_message.assert_called_once_with(message_data)


if __name__ == "__main__":
    unittest.main()
