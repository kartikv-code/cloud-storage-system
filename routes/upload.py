from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import db
from models.file import File
from services.s3_service import (
    upload_file,
    delete_file_from_s3,
    generate_download_url
)

upload_bp = Blueprint("upload", __name__)


@upload_bp.route("/upload", methods=["GET", "POST"])
def upload():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if request.method == "POST":

        if "file" not in request.files:
            flash("Please choose a file.", "danger")
            return redirect(request.url)

        file = request.files["file"]

        if file.filename == "":
            flash("Please choose a file.", "danger")
            return redirect(request.url)

        try:

            filename, file_url, file_size = upload_file(file)

            new_file = File(
                filename=filename,
                s3_key=filename,
                file_url=file_url,
                file_size=file_size,
                user_id=session["user_id"]
            )

            db.session.add(new_file)
            db.session.commit()

            flash("File uploaded successfully!", "success")

            return redirect(url_for("upload.files"))

        except Exception as e:

            db.session.rollback()

            flash(str(e), "danger")

            return redirect(request.url)

    return render_template("upload.html")


@upload_bp.route("/files")
def files():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    search = request.args.get("search")

    query = File.query.filter_by(
        user_id=session["user_id"]
    )

    if search:
        query = query.filter(
            File.filename.contains(search)
        )

    files = query.order_by(
        File.id.desc()
    ).all()

    return render_template(
        "files.html",
        files=files
    )


@upload_bp.route("/download/<int:file_id>")
def download(file_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    file = File.query.filter_by(
        id=file_id,
        user_id=session["user_id"]
    ).first_or_404()

    url = generate_download_url(file.s3_key)

    return redirect(url)


@upload_bp.route("/preview/<int:file_id>")
def preview(file_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    file = File.query.filter_by(
        id=file_id,
        user_id=session["user_id"]
    ).first_or_404()

    return render_template(
        "preview.html",
        file=file
    )


@upload_bp.route("/delete/<int:file_id>")
def delete(file_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    file = File.query.filter_by(
        id=file_id,
        user_id=session["user_id"]
    ).first_or_404()

    try:

        delete_file_from_s3(file.s3_key)

        db.session.delete(file)

        db.session.commit()

        flash("File deleted successfully!", "success")

    except Exception as e:

        db.session.rollback()

        flash(str(e), "danger")

    return redirect(url_for("upload.files"))


@upload_bp.route("/rename/<int:file_id>", methods=["GET", "POST"])
def rename(file_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    file = File.query.filter_by(
        id=file_id,
        user_id=session["user_id"]
    ).first_or_404()

    if request.method == "POST":

        new_name = request.form.get("filename")

        if new_name == "":
            flash("Filename cannot be empty.", "danger")
            return redirect(request.url)

        file.filename = new_name

        db.session.commit()

        flash("Filename updated successfully!", "success")

        return redirect(url_for("upload.files"))

    return render_template(
        "rename.html",
        file=file
    )