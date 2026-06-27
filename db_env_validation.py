import os
from dotenv import load_dotenv

load_dotenv()

env_vars = ["DB_URL","SECRET_KEY"]

db_env:dict[str,str] = {}

for variable in env_vars:
    if variable:
        db_env[variable] = os.getenv(variable)
        print(f"[Info] Imported {variable} to db_env")

    else:
        raise ValueError(f"Missing the environment variable : {variable}")
    
