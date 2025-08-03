# Employee Leave Management System (ELMS) - Flask Application First Task

#Overview: 
Employee Leave Management System (ELMS) is a secure, role-based Flask Web application
that allows employees to apply for leaves, managers to review them, and admin to
manage users and system-wide reports.

##Login Credentials (for testing/demo)
 Role     | Username   | Password    
 Admin    | `admin`    | `admin123`   
 Manager  | `manager`  | `manager123` 
 Employee | `employee` | `employee123` 
 
Tech Stack
- Backend: Flask, Flask-Login, SQLAlchemy
- Frontend: Jinja2, Bootstrap 5
  Database: SQLite
- Reporting: pandas, WeasyPrint

Folder Structure:
├── app/
│ ├── templates/
│ ├── static/
│ ├── routes.py
│ ├── models.py
│ └── forms.py
├── instance/
│ └── database.db ← (auto-created at runtime)
├── config.py
├── requirements.txt
├── run.py
└── README.md


Setup Instructions:
1. Clone the repo
2. Create a virtual environment and activate it
   python -m venv venv
   source venv/bin/activate    # Linux/Mac
   venv\Scripts\activate       # Windows
3. Install dependencies
   pip install -r requirements.txt 
4. Run the app 
   python run.py
