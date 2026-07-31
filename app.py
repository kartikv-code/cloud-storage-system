from flask import Flask, render_template
from flask_session import Session

from config import Config
from database import db
from oauth_client import oauth

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
Session(app)
oauth.init_app(app)


oauth.register(
    name="google",
    client_id=app.config["GOOGLE_CLIENT_ID"],
    client_secret=app.config["GOOGLE_CLIENT_SECRET"],
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={
        "scope": "openid email profile"
    }
)


from models.user import User
from models.file import File


with app.app_context():
    db.create_all()

from routes.auth import auth
from routes.upload import upload_bp

app.register_blueprint(auth)
app.register_blueprint(upload_bp)


@app.route("/")
def home():
    return render_template("home.html")


if __name__ == "__main__":
    app.run(debug=True)