from flask import Flask, render_template
from flask_login import login_required, current_user
from extensions import db, login_manager
from auth import auth_bp
from db_env_validation import db_env
import models

app = Flask(__name__)

app.config['SECRET_KEY'] = db_env["SECRET_KEY"]
app.config['SQLALCHEMY_DATABASE_URI'] = db_env["DB_URL"]
app.register_blueprint(auth_bp)
db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = 'auth.login'


@app.route("/")
def index():
   return "Hello World"

@app.route("/dashboard")
@login_required
def dashboard():
   return render_template("dashboard.html")

if __name__ == "__main__":
   with app.app_context():
      db.create_all()
   app.run(host="127.0.0.1",port=5462)
