\
    # CW2 Multi-Domain Intelligence Platform (Option A)
    ## Quickstart (Option A - Simple & Clear)

    Requirements:
    - Python 3.8+
    - Install dependencies: `pip install -r requirements.txt` (the file contains bcrypt, pandas, streamlit etc.)

    Basic commands:

    - Initialize DB and see users:
      `python main.py`

    - Register a new user:
      `python auth.py register alice password123 student`

    - Login as a user:
      `python auth.py login alice password123`

    - List users:
      `python auth.py list`

    The code follows a simple structure intended for coursework. Files of interest:
    - `app/data/db.py` - DB helpers and initialize_db()
    - `app/data/users.py` - simple user CRUD functions
    - `auth.py` - command-line register/login utility using bcrypt
