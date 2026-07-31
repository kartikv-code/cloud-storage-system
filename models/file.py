from database import db
from datetime import datetime


class File(db.Model):

    __tablename__ = "files"

    id = db.Column(db.Integer, primary_key=True)

    filename = db.Column(db.String(255), nullable=False)

    s3_key = db.Column(db.String(255), nullable=False)

    file_url = db.Column(db.String(500), nullable=False)

    file_size = db.Column(db.Integer, nullable=False)

    uploaded_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    def __repr__(self):
        return f"<File {self.filename}>"