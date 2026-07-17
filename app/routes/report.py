from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import get_db
from app.routes.dashboard import login_required
from app.routes.department import admin_required
import json

report_bp = Blueprint('report', __name__, url_prefix='/reports')

@report_bp.route('/')
@login_required
@admin_required
def index():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    # 1. Employee Count by Department
    cursor.execute("""
        SELECT d.name as department, COUNT(e.id) as employee_count
        FROM departments d
        LEFT JOIN employees e ON d.id = e.department_id
        GROUP BY d.id
    """)
    dept_stats = cursor.fetchall()
    
    # Prepare data for Chart.js
    dept_labels = [row['department'] for row in dept_stats]
    dept_data = [row['employee_count'] for row in dept_stats]
    
    # 2. Project Status Distribution
    cursor.execute("""
        SELECT status, COUNT(id) as count
        FROM projects
        GROUP BY status
    """)
    proj_stats = cursor.fetchall()
    
    proj_labels = [row['status'] for row in proj_stats]
    proj_data = [row['count'] for row in proj_stats]
    
    # 3. Overall Totals
    cursor.execute("SELECT COUNT(*) as total FROM employees")
    total_employees = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as total FROM departments")
    total_departments = cursor.fetchone()['total']
    
    cursor.execute("SELECT SUM(net_salary) as total_payroll FROM payroll")
    total_payroll = cursor.fetchone()['total_payroll'] or 0
    
    cursor.close()
    
    # We pass the data to the template. json.dumps ensures it is formatted correctly for JavaScript arrays
    return render_template('reports/index.html',
                           dept_labels=json.dumps(dept_labels),
                           dept_data=json.dumps(dept_data),
                           proj_labels=json.dumps(proj_labels),
                           proj_data=json.dumps(proj_data),
                           total_employees=total_employees,
                           total_departments=total_departments,
                           total_payroll=total_payroll)
