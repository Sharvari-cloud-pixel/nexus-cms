from flask import Blueprint, render_template, session, redirect, url_for
from app.models import get_db
from functools import wraps

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@dashboard_bp.route('/')
@login_required
def index():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    user_id = session.get('user_id')
    role = session.get('role')
    
    # ---------------- ADMIN DASHBOARD ----------------
    if role == 'admin':
        cursor.execute("SELECT COUNT(*) as total FROM employees")
        total_employees = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM departments")
        total_departments = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM projects WHERE status != 'Completed'")
        active_projects = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM leaves WHERE status = 'Pending'")
        pending_leaves = cursor.fetchone()['total']
        
        cursor.close()
        
        return render_template('dashboard.html', 
                               role=role,
                               total_employees=total_employees,
                               total_departments=total_departments,
                               active_projects=active_projects,
                               pending_leaves=pending_leaves)
                               
    # ---------------- EMPLOYEE DASHBOARD ----------------
    else:
        # Fetch my active projects count
        cursor.execute("""
            SELECT COUNT(*) as total 
            FROM employee_projects ep 
            JOIN projects p ON ep.project_id = p.id 
            WHERE ep.employee_id = %s AND p.status != 'Completed'
        """, (user_id,))
        my_active_projects = cursor.fetchone()['total']
        
        # Fetch pending leaves
        cursor.execute("SELECT COUNT(*) as total FROM leaves WHERE employee_id = %s AND status = 'Pending'", (user_id,))
        my_pending_leaves = cursor.fetchone()['total']
        
        # Get the latest payslip amount
        cursor.execute("SELECT net_salary FROM payroll WHERE employee_id = %s ORDER BY payment_date DESC LIMIT 1", (user_id,))
        last_payslip = cursor.fetchone()
        last_net_salary = last_payslip['net_salary'] if last_payslip else 0
        
        # Check if they punched in today
        from datetime import datetime
        today = datetime.today().strftime('%Y-%m-%d')
        cursor.execute("SELECT time_in, time_out FROM attendance WHERE employee_id = %s AND date = %s", (user_id, today))
        attendance = cursor.fetchone()
        
        if not attendance:
            attendance_status = "Not Punched In"
        elif attendance and not attendance['time_out']:
            attendance_status = "Currently Punched In"
        else:
            attendance_status = "Shift Completed"
        
        cursor.close()
        
        return render_template('dashboard.html', 
                               role=role,
                               my_active_projects=my_active_projects,
                               my_pending_leaves=my_pending_leaves,
                               last_net_salary=last_net_salary,
                               attendance_status=attendance_status)
