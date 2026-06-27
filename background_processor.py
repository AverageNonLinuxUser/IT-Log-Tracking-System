# Provides the function for processing parsing logs in the background
from models import db, Log

def process_log_background(app, raw_text, service_name):

    with app.app_context():
        print(f"[Thread] Processing started for service: {service_name}")
        
        # try:
        #     lines = raw_text.splitlines()
            
        #     new_log = Log(
        #         service_names=service_name,
        #         content=raw_text,
        #         imported_by=user_id
        #     )
            
        #     db.session.add(new_log)
        #     db.session.commit()
        #     print("[Thread] Success! Saved log to database.")
            
        # except Exception as e:
        #     db.session.rollback()
        #     print(f"[Thread Error] Failed to process log: {str(e)}")
