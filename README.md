# CloudNotes – Student Cloud Storage

CloudNotes is a cloud-based storage application designed for students to securely store, manage, search, and access academic resources.

The application uses AWS cloud services for file storage, metadata management, automatic file categorization, and access control.

## Features

- Upload academic files
- Store files securely in Amazon S3
- Download stored files
- Delete files from S3 and synchronize metadata
- Search files by filename
- Filter files by document category
- Display file size and upload time
- Store file metadata in Amazon DynamoDB
- Automatically detect file categories using AWS Lambda
- Dashboard showing file statistics
- Controlled AWS resource access using IAM
- Modern dark-themed web interface

## AWS Services Used

### Amazon S3
Stores the actual academic files securely in the cloud.

### Amazon DynamoDB
Stores file metadata such as:
- File name
- File size
- Category
- Upload time
- Unique note ID

### AWS Lambda
Automatically processes newly uploaded files and detects their categories based on file type.

### AWS IAM
Provides controlled permissions for accessing the AWS resources used by the application.

## Technology Stack

### Frontend
- HTML5
- CSS3
- Bootstrap 5
- JavaScript

### Backend
- Python
- Flask
- Boto3

### Cloud
- Amazon S3
- Amazon DynamoDB
- AWS Lambda
- AWS IAM

## Project Structure

```text
cloud-storage-notes-awscloud/
│
├── src/
│   ├── app.py
│   ├── config.py
│   ├── s3_manager.py
│   ├── dynamodb_manager.py
│   │
│   ├── templates/
│   │   └── index.html
│   │
│   └── static/
│       └── css/
│           └── style.css
│
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## How It Works

```text
                  ┌─────────────────────┐
                  │      Student        │
                  │   Web Application   │
                  └──────────┬──────────┘
                             │
                             ▼
                    ┌────────────────┐
                    │  Flask Backend │
                    └───────┬────────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
        ┌───────────┐ ┌────────────┐ ┌────────────┐
        │ Amazon S3 │ │ DynamoDB   │ │ AWS Lambda │
        │   Files   │ │  Metadata  │ │ Categories │
        └───────────┘ └────────────┘ └──────┬─────┘
                                             │
                                             ▼
                                      Update DynamoDB
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/mallidimohan41297/cloud-storage-notes-awscloud.git
cd cloud-storage-notes-awscloud
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv .venv
```

Activate it:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root.

```env
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=your_aws_region
AWS_BUCKET_NAME=your_s3_bucket_name
AWS_DYNAMODB_TABLE=student_notes
FLASK_SECRET_KEY=your_flask_secret_key
```

**Important:** Never upload `.env` or AWS credentials to GitHub.

Add this to `.gitignore`:

```gitignore
.venv/
.env
__pycache__/
*.pyc
```

## Run the Application

From the project root:

```bash
python -m src.app
```

The application will be available at:

```text
http://127.0.0.1:5000
```

## AWS Configuration

Before running the application, configure the following AWS resources:

### S3 Bucket

Create an S3 bucket for storing academic files.

Example:

```text
niveditha-student-notes-2026
```

### DynamoDB Table

Create a DynamoDB table:

```text
student_notes
```

Partition key:

```text
note_id
```

Type:

```text
String
```

### Lambda Function

Create a Lambda function that is triggered when a new object is uploaded to the S3 bucket.

The Lambda function:
1. Receives the S3 upload event.
2. Reads the uploaded filename.
3. Determines the file category.
4. Finds the corresponding metadata record in DynamoDB.
5. Updates the category field.

Example categories:

```text
PDF Document
Word Document
Text File
PowerPoint Presentation
Excel Spreadsheet
Image
CSV File
Other File
```

### IAM

IAM policies are used to control access to S3 and DynamoDB resources.

The application should use an IAM user or role with only the permissions required by the application.

## Application Workflow

### Upload

```text
Student selects file
        ↓
Flask receives file
        ↓
File uploaded to S3
        ↓
Metadata stored in DynamoDB
        ↓
S3 event triggers Lambda
        ↓
Lambda detects category
        ↓
DynamoDB category updated
        ↓
Category displayed in application
```

### Search

The user enters a filename or keyword.

The Flask application retrieves matching files from S3 and displays them in the file list.

### Filter

The user selects a category such as:

```text
PDF Document
Word Document
Image
Text File
```

The application displays files belonging to the selected category.

### Download

The application generates a secure S3 presigned URL so the user can download the selected file without making the S3 bucket public.

### Delete

When a file is deleted:
- The file is removed from S3.
- Its corresponding metadata is removed from DynamoDB.

## Security

- S3 bucket is kept private.
- AWS credentials are stored in environment variables.
- `.env` is excluded from Git.
- IAM permissions are used to control AWS resource access.
- Files are accessed through presigned URLs instead of making the S3 bucket public.

## Future Improvements

Possible future improvements include:

- User authentication
- Individual user storage
- File preview
- Folder organization
- Pagination
- Improved mobile responsiveness
- File sharing
- Storage usage tracking
- More advanced file search
- Admin dashboard

## Learning Outcomes

This project demonstrates practical use of:

- Cloud storage
- AWS S3
- NoSQL databases
- DynamoDB
- Serverless computing
- AWS Lambda
- IAM
- REST-style Flask application development
- Python and Boto3
- Cloud-based file management
- Event-driven architecture

## Author

**Niveditha B P**

Computer Science Engineering Student

GitHub: https://github.com/Nivedithabp18
