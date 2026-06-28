# Log Analyzer
A work in progress. Come back later!

# parsers
The parsers folder contains the python scripts necessary for parsing raw logs and converting them into a format that can be input into the Logs table in the database. Each script starts with service name followed by an underscore and v with version name coming after. 

# Installation (Command Prompt)
1. Clone this git repository using "git clone https://github.com/AverageNonLinuxUser/IT-Log-Tracking-System"
2. Enter the newly created folder using cd "IT-Log-Tracking-System"
3. Now create a virtual environment inside the cloned repository using "python -m venv .venv"
4. Activate the virtual environment with ".venv\Scripts\activate" (if on Windows) or ".venv/bin/activate" (if on Linux)
5. Then you can install the required packages using "pip install -r requirements.txt"
6. You also have to create a .env file too! Just copy the contents of .env.example and replace the part after the equal sign with the correct value e.g. SECRET_KEY=Testing

and thats it! You can start the web application by using "python app.py"