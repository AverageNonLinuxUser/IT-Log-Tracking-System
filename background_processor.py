# Provides the function for processing parsing logs in the background
from parsers import get_parser
from models import db, Log

def process_log_background(app, raw_text:str, service_name:str, imported_by_username:str):

    with app.app_context():
        print(f"[Thread] Processing started for service: {service_name}")
        log_parser = get_parser(service_name)
        parsed_info = log_parser(raw_text,imported_by_username)

        if len(parsed_info) == 0:
            print("[WARNING] No info was extracted from the log.")
            return

        try:
            db.session.bulk_insert_mappings(Log, parsed_info)
            db.session.commit()
            print(f"[Thread] Adding the extracted info to the database.")

        except Exception as e:
            db.session.rollback()
            print(f"[Thread Error] Failed to process log: {str(e)}")
        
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
