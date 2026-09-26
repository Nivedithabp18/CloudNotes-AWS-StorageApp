from flask import Flask, render_template, request, redirect, url_for, flash
from src.config import Config
from src.s3_manager import S3Manager
from src.dynamodb_manager import DynamoDBManager
from werkzeug.utils import secure_filename
from datetime import datetime
import uuid

app = Flask(__name__)
app.config.from_object(Config)
s3 = S3Manager()
db = DynamoDBManager()

@app.route('/', methods=['GET'])
def index():

    # Which page/section is currently selected
    current_view = request.args.get('view', 'home')

    # Search and category filter
    query = request.args.get('search', '')
    category_filter = request.args.get('category', '')

    # Get files from S3
    files = s3.list_files(query)

    # Get metadata from DynamoDB
    notes = db.list_notes()

    note_metadata = {
        note["filename"]: note
        for note in notes
    }

    # Attach DynamoDB metadata to S3 files
    for file in files:

        metadata = note_metadata.get(file["key"])

        if metadata:

            file["note_id"] = metadata.get("note_id")

            file["file_size"] = int(
                metadata.get("file_size", 0)
            )

            file["uploaded_at"] = metadata.get(
                "uploaded_at"
            )

            file["category"] = metadata.get(
                "category",
                "Unknown"
            )

    # -------------------------------------------------
    # Sort newest first
    # -------------------------------------------------

    files.sort(
        key=lambda x: x.get(
            "uploaded_at",
            x.get("last_modified", "")
        ),
        reverse=True
    )

    # -------------------------------------------------
    # Category filter
    # -------------------------------------------------

    if category_filter:

        files = [
            file
            for file in files
            if file.get(
                "category",
                "Unknown"
            ) == category_filter
        ]

    # -------------------------------------------------
    # Recent Files
    # -------------------------------------------------

    if current_view == "recent":

        files = files[:10]

    # -------------------------------------------------
    # Dashboard statistics
    # -------------------------------------------------

    all_files = s3.list_files("")

    for file in all_files:

        metadata = note_metadata.get(file["key"])

        if metadata:

            file["category"] = metadata.get(
                "category",
                "Unknown"
            )

            file["file_size"] = int(
                metadata.get("file_size", 0)
            )

            file["uploaded_at"] = metadata.get(
                "uploaded_at"
            )

    total_files = len(all_files)

    pdf_count = sum(
        1
        for file in all_files
        if file.get("category") == "PDF Document"
    )

    document_count = sum(
        1
        for file in all_files
        if file.get("category") == "Word Document"
    )

    image_count = sum(
        1
        for file in all_files
        if file.get("category") == "Image"
    )

    stats = {

        "total": total_files,

        "pdf": pdf_count,

        "documents": document_count,

        "images": image_count

    }

    # -------------------------------------------------
    # Available categories
    # -------------------------------------------------

    categories = sorted(
        set(
            file.get(
                "category",
                "Unknown"
            )
            for file in all_files
        )
    )

    return render_template(

        "index.html",

        files=files,

        query=query,

        category_filter=category_filter,

        categories=categories,

        stats=stats,

        current_view=current_view

    )


@app.route('/upload', methods=['POST'])
def upload():

    if 'file' not in request.files:

        flash(
            "No file selected.",
            "danger"
        )

        return redirect(url_for(
            'index',
            view='files'
        ))


    file = request.files['file']


    if file.filename == '':

        flash(
            "No file selected.",
            "danger"
        )

        return redirect(url_for(
            'index',
            view='files'
        ))


    filename = secure_filename(
        file.filename
    )


    # Get file size

    file.seek(0, 2)

    file_size = file.tell()

    file.seek(0)


    # Upload to S3

    if s3.upload_file(
        file,
        filename
    ):

        note_id = str(
            uuid.uuid4()
        )


        # Save metadata

        db.add_note(

            note_id=note_id,

            filename=filename,

            file_size=file_size,

            uploaded_at=datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

        )


        flash(
            f"{filename} uploaded successfully!",
            "success"
        )

    else:

        flash(
            "Upload failed.",
            "danger"
        )


    # Show My Files after upload

    return redirect(
        url_for(
            'index',
            view='files'
        )
    )

@app.route('/download/<path:filename>')
def download(filename):
    url = s3.get_download_url(filename)
    if url:
        return redirect(url)
    flash("Failed to generate secure download link.", "danger")
    return redirect(url_for('index'))

@app.route('/delete/<path:filename>', methods=['POST'])
def delete(filename):

    s3_deleted = s3.delete_file(filename)

    note = db.get_note_by_filename(filename)

    dynamodb_deleted = True


    if note:

        dynamodb_deleted = db.delete_note(
            note["note_id"]
        )


    if s3_deleted and dynamodb_deleted:

        flash(
            f"Deleted {filename} successfully.",
            "success"
        )

    elif s3_deleted:

        flash(
            f"Deleted {filename} from S3, "
            "but DynamoDB metadata could not be deleted.",
            "warning"
        )

    else:

        flash(
            "Deletion failed.",
            "danger"
        )


    return redirect(
        url_for(
            'index',
            view='files'
        )
    )

if __name__ == "__main__":
    app.run(debug=True)