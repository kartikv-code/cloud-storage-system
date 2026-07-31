import os
import boto3
from dotenv import load_dotenv
from werkzeug.utils import secure_filename

load_dotenv()

BUCKET_NAME = os.getenv("AWS_BUCKET_NAME")

s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)


def upload_file(file):

    filename = secure_filename(file.filename)

    # Get file size
    file.seek(0, 2)
    file_size = file.tell()
    file.seek(0)

    s3.upload_fileobj(
        file,
        BUCKET_NAME,
        filename
    )

    file_url = f"https://{BUCKET_NAME}.s3.{os.getenv('AWS_REGION')}.amazonaws.com/{filename}"

    return filename, file_url, file_size


def delete_file_from_s3(s3_key):

    s3.delete_object(
        Bucket=BUCKET_NAME,
        Key=s3_key
    )


def generate_download_url(s3_key):

    return s3.generate_presigned_url(
        "get_object",
        Params={
            "Bucket": BUCKET_NAME,
            "Key": s3_key
        },
        ExpiresIn=3600
    )