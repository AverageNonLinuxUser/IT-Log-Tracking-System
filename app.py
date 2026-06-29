# module imports
import json, threading
from flask import Flask, render_template, request, jsonify, current_app, redirect
from flask_login import login_required, current_user
from flask_migrate import Migrate
from sqlalchemy import cast, String, Integer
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

with open("configs/drop_down_options.json") as f:
   configs = json.load(f)
   services: list[dict[str,any]] = configs["available_services"]
   order_options: list[str] = configs["order_by"]
   logs_col_names: list[str] = configs["tables"]["logs"]
   print("[Info] Available log types : ",services)
   print("[Info] Table logs column names : ",logs_col_names)
   service_names: list[str] = []
   for service in services:
      for version in service["versions"]:
         service_names.append(combine_service_info(service["name"],version))

@app.route("/", methods=["GET"])
def index():
   return render_template("index.html")

@login_required
@app.route("/dashboard", methods=["GET"])
def dashboard():
   return redirect("/dashboard/view")

@login_required
@app.route("/dashboard/view", methods=["GET"])
def view_logs():
   default = {'page':1, 'order_by':'created_at', 'search_by':logs_col_names[0], 'search':''}
   configs = {**default, **request.args}
   configs["page"] = int(configs["page"])
   column = getattr(Log, configs["search_by"])

   if isinstance(column.type, String):
      filter_condition = column.ilike(f"%{configs['search']}%")

   else:
      filter_condition = cast(column, String).ilike(f"%{configs['search']}%")

   if configs['search'] != '':
      query = db.select(Log).order_by(getattr(Log, configs['order_by']).desc()).filter(filter_condition)
   
   else:
      query = db.select(Log).order_by(getattr(Log, configs['order_by']).desc())

   pagination = db.paginate(query, page=configs['page'], per_page=20, error_out=False)
   return render_template("dashboard.html", pagination=pagination, **configs,order_by_options=order_options, logs_col_names=logs_col_names)

@login_required
@app.route("/dashboard/upload",methods = ["GET","POST"])
def upload_log():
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
         return jsonify({
            "status": "failed",
            "message": "Failed to decode the text."
         }), 400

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
