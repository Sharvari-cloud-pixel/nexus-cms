from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import get_db
from app.routes.dashboard import login_required
from app.routes.department import admin_required
from datetime import datetime

payroll_bp = Blueprint('payroll', __name__, url_prefix='/payroll')

@payroll_bp.route('/')
@login_required
@admin_required
def index():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    query = """
        SELECT p.*, e.first_name, e.last_name, e.emp_id 
        FROM payroll p
        JOIN employees e ON p.employee_id = e.id
        ORDER BY p.payment_date DESC
    """
    cursor.execute(query)
    payrolls = cursor.fetchall()
    cursor.close()
    
    return render_template('payroll/index.html', payrolls=payrolls)

@payroll_bp.route('/generate', methods=['GET', 'POST'])
@login_required
@admin_required
def generate():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    if request.method == 'POST':
        employee_id = request.form['employee_id']
        month_year = request.form['month_year'] # Format YYYY-MM
        bonuses = float(request.form.get('bonuses', 0))
        deductions = float(request.form.get('deductions', 0))
        
        try:
            # Fetch employee's base salary
            cursor.execute("SELECT base_salary FROM employees WHERE id = %s", (employee_id,))
            emp = cursor.fetchone()
            
            if not emp or not emp['base_salary']:
                flash("Selected employee does not have a base salary set.", "error")
                return redirect(url_for('payroll.generate'))
                
            base_salary = float(emp['base_salary'])
            net_salary = base_salary + bonuses - deductions
            
            # Check if payroll already generated for this month
            cursor.execute("SELECT id FROM payroll WHERE employee_id = %s AND month_year = %s", (employee_id, month_year))
            if cursor.fetchone():
                flash(f"Payroll for {month_year} has already been generated for this employee.", "error")
                return redirect(url_for('payroll.generate'))
                
            payment_date = datetime.today().strftime('%Y-%m-%d')
            
            insert_query = """
                INSERT INTO payroll (employee_id, month_year, basic_salary, deductions, bonuses, net_salary, payment_date) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(insert_query, (employee_id, month_year, base_salary, deductions, bonuses, net_salary, payment_date))
            db.commit()
            
            flash("Payroll generated successfully!", "success")
            return redirect(url_for('payroll.index'))
            
        except Exception as e:
            flash(f"Error generating payroll: {e}", "error")
            
    # GET: fetch employees for dropdown
    cursor.execute("SELECT id, first_name, last_name, emp_id, base_salary FROM employees ORDER BY first_name")
    employees = cursor.fetchall()
    cursor.close()
    
    return render_template('payroll/generate.html', employees=employees)

@payroll_bp.route('/my-slips')
@login_required
def my_slips():
    user_id = session.get('user_id')
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM payroll WHERE employee_id = %s ORDER BY payment_date DESC", (user_id,))
    payrolls = cursor.fetchall()
    cursor.close()
    
    return render_template('payroll/my_slips.html', payrolls=payrolls)

@payroll_bp.route('/slip/<int:id>')
@login_required
def view_slip(id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    query = """
        SELECT p.*, e.first_name, e.last_name, e.emp_id, e.designation, d.name as department_name
        FROM payroll p
        JOIN employees e ON p.employee_id = e.id
        LEFT JOIN departments d ON e.department_id = d.id
        WHERE p.id = %s
    """
    cursor.execute(query, (id,))
    slip = cursor.fetchone()
    cursor.close()
    
    if not slip:
        flash("Payslip not found.", "error")
        return redirect(url_for('dashboard.index'))
        
    # Security: Ensure employees can only view their own slips (admins can view all)
    if session.get('role') != 'admin' and slip['employee_id'] != session.get('user_id'):
        flash("Unauthorized access.", "error")
        return redirect(url_for('dashboard.index'))
        
    return render_template('payroll/slip.html', slip=slip)
