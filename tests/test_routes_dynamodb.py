"""Unit tests for AWS DynamoDB routes in the application."""

import unittest
from unittest.mock import MagicMock, patch

from app.routes import dynamodb_routes
from app.schemas.aws_resources_basemodels import DynamoDBTableBaseModel


class TestDynamoDBRoutes(unittest.TestCase):
    """Unit tests for DynamoDB routes.

    Covers:
    - Table creation and deletion
    - Field validation handling
    - Interaction with helper classes (mocked)
    """

    @patch("app.routes.dynamodb_routes.required_fields_is_filled")
    def test_create_table_success(self, mock_validator):
        """Tests that create_table returns a success message and calls
        'new_resource' when all mandatory fields are present."""
        mock_helper = MagicMock()
        table_data = DynamoDBTableBaseModel(table_name="table", partition_key="id")
        mock_validator.return_value = True
        response = dynamodb_routes.create_table(
            table_data, dynamodb_helper=mock_helper
        )
        self.assertEqual(response["message"], "Table created successfully")
        mock_helper.new_resource.assert_called_once_with(table_data)

    @patch("app.routes.dynamodb_routes.required_fields_is_filled")
    def test_delete_table_success(self, mock_validator):
        """Tests that delete_table returns a success message and calls
        'delete_resource' when all mandatory fields are present."""
        mock_helper = MagicMock()
        table_data = DynamoDBTableBaseModel(table_name="table", partition_key="id")
        mock_validator.return_value = True
        response = dynamodb_routes.delete_table(
            table_data, dynamodb_helper=mock_helper
        )
        self.assertEqual(response["message"], "Table deleted successfully")
        mock_helper.delete_resource.assert_called_once_with(table_data)

    @patch("app.routes.dynamodb_routes.required_fields_is_filled")
    def test_list_tables(self, mock_validator):
        """Tests that list_tables returns the helper's list_resources
        result."""
        mock_helper = MagicMock()
        mock_helper.list_resources.return_value = [{"TableName": "table"}]
        mock_validator.return_value = True
        response = dynamodb_routes.list_tables(dynamodb_helper=mock_helper)
        self.assertEqual(response, [{"TableName": "table"}])


if __name__ == "__main__":
    unittest.main()
