# module imports
import json, threading
from flask import Flask, render_template, request, jsonify, current_app
from flask_login import login_required, current_user
from flask_migrate import Migrate
# importing from other python files
from extensions import db, login_manager
from auth import auth_bp
from db_env_validation import db_env
from background_processor import process_log_background
from basic_utils import combine_service_info
from models import Log

app = Flask(__name__)

app.config['SECRET_KEY'] = db_env["SECRET_KEY"]
app.config['SQLALCHEMY_DATABASE_URI'] = db_env["DB_URL"]
app.register_blueprint(auth_bp)
db.init_app(app)
migrate = Migrate(app, db)
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
with open("configs/available_services.json") as f:
   services = json.load(f)
   print("[Info] Available log types : ",services)
   service_names:list[str] = []
   for service in services:
      for version in service["versions"]:
         service_names.append(combine_service_info(service["name"],version))

@app.route("/")
def index():
   return render_template("index.html")

@app.get("/dashboard")
@login_required
def dashboard():
   logs = Log.query.all()
   return render_template("dashboard.html", logs=logs)

@app.route("/dashboard/upload",methods = ["GET","POST"])
@login_required
def log_upload():
   if request.method == "GET":
      return render_template("upload_page.html", service_names=service_names)
   
   elif request.method == "POST":
      log_file = request.files.get("file")
      service_name = request.form.get("service_name")

      if not log_file or log_file.filename == '':
         return {"error": "No file uploaded"}, 400

      raw_bytes = log_file.read()

      try:
         log_text = raw_bytes.decode('utf-8')

      except UnicodeDecodeError:
         # fallback
         log_text = raw_bytes.decode('latin-1')

      app = current_app._get_current_object()
      process_log_background(app, log_text, service_name, current_user.username)
      return jsonify({
        "status": "accepted",
        "message": f"Log received for {service}. Processing in background..."
      }), 202
   
   else:
      return render_template("error.html", "Not a valid method!"),400

if __name__ == "__main__":
   with app.app_context():
      db.create_all()
   app.run(host="127.0.0.1",port=5462,debug=True)
