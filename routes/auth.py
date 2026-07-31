from flask import Blueprint, url_for, redirect, session, render_template
from oauth_client import oauth
from models.user import User
from database import db

auth = Blueprint("auth", __name__)


@auth.route("/login")
def login():

    redirect_uri = url_for("auth.authorize", _external=True)

    return oauth.google.authorize_redirect(redirect_uri)


@auth.route("/authorize")
def authorize():

    token = oauth.google.authorize_access_token()

    user_info = token["userinfo"]

    user = User.query.filter_by(
        email=user_info["email"]
    ).first()

    if not user:

        user = User(
            google_id=user_info["sub"],
            name=user_info["name"],
            email=user_info["email"],
            picture=user_info.get("picture")
        )

        db.session.add(user)
        db.session.commit()

    session["user_id"] = user.id
    session["name"] = user.name
    session["email"] = user.email
    session["picture"] = user.picture

    return render_template(
        "dashboard.html",
        user=user
    )


@auth.route("/logout")
def logout():

    session.clear()

    return redirect("/")