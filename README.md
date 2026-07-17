# Nexus CMS - Company Management System

Nexus CMS is a comprehensive, full-stack Company Management System built with Python, Flask, and MySQL. 
It was developed as a major project for an MCA program, demonstrating proficiency in Backend architecture, MVC design patterns, Relational Database management, and custom Frontend development.

## 🚀 Features

### Admin Capabilities
* **Dashboard Analytics:** High-level statistics and recent activities.
* **Department Management:** Complete CRUD operations for organizational structures.
* **Employee Management:** Secure creation and management of employee accounts with auto-generated IDs and hashed passwords.
* **Project Management:** Track company projects and assign specific teams using many-to-many database relationships.
* **Leave & Attendance:** Monitor daily punch-ins and approve/reject leave requests.
* **Payroll Processing:** Generate salary slips with dynamic net-pay calculations (bonuses, deductions).
* **Reporting:** Visual analytics using Chart.js to track departmental distribution and project statuses.

### Employee Capabilities
* **Personalized Dashboard:** A customized view of active tasks, leave statuses, and latest salary.
* **Mark Attendance:** A real-time punch-in/punch-out portal.
* **Apply for Leave:** Securely submit time-off requests to administration.
* **Payslips:** View and print beautifully formatted, secure salary slips.

## 🛠️ Technology Stack

* **Backend Environment:** Python 3.x
* **Web Framework:** Flask (utilizing Blueprints for modular routing)
* **Database:** MySQL
* **Frontend Structure:** HTML5 (Jinja Templating)
* **Frontend Styling:** 100% Custom CSS3 (Flexbox/Grid used for responsive layouts; NO external frameworks like Bootstrap or Tailwind were used, ensuring complete control over the design system).
* **Data Visualization:** Chart.js
* **Security:** Werkzeug for robust Password Hashing and Flask Sessions for authentication.

## 📁 Project Structure (MVC Pattern)

```text
Nexus-CMS/
│
├── app/                        # Application Package
│   ├── __init__.py             # App Factory & Blueprint Registration
│   ├── models.py               # Database Connection & Initialization
│   │
│   ├── routes/                 # Controllers (Routing Logic)
│   │   ├── auth.py
│   │   ├── dashboard.py
│   │   ├── department.py
│   │   ├── employee.py
│   │   ├── project.py
│   │   ├── attendance.py
│   │   ├── leave.py
│   │   ├── payroll.py
│   │   └── report.py
│   │
│   ├── static/                 # Static Assets
│   │   └── css/
│   │       └── style.css       # Custom Premium Stylesheet
│   │
│   └── templates/              # Views (HTML)
│       ├── layout.html         # Base template with navigation
│       ├── dashboard.html
│       ├── auth/
│       ├── departments/
│       ├── employees/
│       ├── projects/
│       ├── attendance/
│       ├── leaves/
│       ├── payroll/
│       └── reports/
│
├── venv/                       # Virtual Environment
├── config.py                   # Application Configurations
├── run.py                      # Application Entry Point
└── database_schema.sql         # SQL script to recreate the database
```

## ⚙️ Local Deployment / Setup Instructions

Follow these steps to run the project on a local development server:

1. **Clone the Repository:**
   Download the source code to your local machine.

2. **Set up the Database:**
   * Ensure you have MySQL Server installed and running (e.g., via XAMPP or standalone).
   * Log into MySQL and create a database named `company_db`.
   * The application is configured to automatically generate the necessary tables on the first run, but you can also manually import a `.sql` dump if provided.

3. **Configure Database Credentials:**
   * Open `config.py`.
   * Update the `MYSQL_USER` and `MYSQL_PASSWORD` variables to match your local MySQL configuration (Default is often user: `root` and password: `""`).

4. **Set up Python Environment:**
   * Open a terminal in the project root directory.
   * Create a virtual environment: `python -m venv venv`
   * Activate the virtual environment:
     * Windows: `venv\Scripts\activate`
     * Mac/Linux: `source venv/bin/activate`
   * Install the required packages: `pip install flask mysql-connector-python werkzeug`

5. **Run the Application:**
   * Start the Flask development server: `python run.py`
   * Open your web browser and navigate to: `http://localhost:5000`

6. **Initial Login:**
   * The first time you start the app, a default Admin account is created automatically.
   * **Username/Email:** `admin@company.com`
   * **Password:** `admin123`

## 🎓 Academic Note
This project was designed entirely from scratch, focusing on writing clean, modular, and maintainable code without relying on heavy frontend frameworks or ORMs (Object-Relational Mappers), thereby demonstrating a strong foundational understanding of Web Architecture and SQL.
