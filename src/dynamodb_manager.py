import boto3
from botocore.exceptions import ClientError
from src.config import Config


class DynamoDBManager:

    def __init__(self):
        Config.validate()

        self.dynamodb = boto3.resource(
            "dynamodb",
            aws_access_key_id=Config.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=Config.AWS_SECRET_ACCESS_KEY,
            region_name=Config.AWS_REGION
        )

        self.table = self.dynamodb.Table(Config.AWS_DYNAMODB_TABLE)

    def add_note(self, note_id, filename, file_size, uploaded_at, category):
        try:
            self.table.put_item(
                Item={
                    "note_id": note_id,
                    "filename": filename,
                    "file_size": file_size,
                    "uploaded_at": uploaded_at,
                    "category": category
                }
            )
            return True

        except ClientError as e:
            print(f"DynamoDB Insert Error: {e}")
            return False

    def get_note(self, note_id):
        try:
            response = self.table.get_item(
                Key={"note_id": note_id}
            )
            return response.get("Item")

        except ClientError as e:
            print(f"DynamoDB Get Error: {e}")
            return None

    def list_notes(self):
        try:
            response = self.table.scan()
            return response.get("Items", [])

        except ClientError as e:
            print(f"DynamoDB Scan Error: {e}")
            return []

    def get_note_by_filename(self, filename):
        try:
            response = self.table.scan(
                FilterExpression="filename = :filename",
                ExpressionAttributeValues={
                    ":filename": filename
                }
            )

            items = response.get("Items", [])

            if items:
                return items[0]

            return None

        except ClientError as e:
            print(f"DynamoDB Search Error: {e}")
            return None
    def update_category(self, note_id, category):
        try:
            self.table.update_item(
                Key={"note_id": note_id},
                UpdateExpression="SET category = :category",
                ExpressionAttributeValues={
                    ":category": category
                }
            )
            return True

        except ClientError as e:
            print(f"DynamoDB Category Update Error: {e}")
            return False
        


    def delete_note(self, note_id):
        try:
            self.table.delete_item(
                Key={"note_id": note_id}
            )
            return True

        except ClientError as e:
            print(f"DynamoDB Delete Error: {e}")
            return False