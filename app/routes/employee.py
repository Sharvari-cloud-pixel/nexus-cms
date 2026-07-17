from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash
from app.models import get_db
from app.routes.dashboard import login_required
from app.routes.department import admin_required
import random
import string

employee_bp = Blueprint('employee', __name__, url_prefix='/employees')

def generate_emp_id():
    """Generates a random employee ID like EMP-A1B2"""
    suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"EMP-{suffix}"

@employee_bp.route('/')
@login_required
@admin_required
def index():
    search_query = request.args.get('search', '')
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    # We use a JOIN to get the department name along with the employee details
    if search_query:
        query = """
            SELECT e.*, d.name as department_name 
            FROM employees e 
            LEFT JOIN departments d ON e.department_id = d.id 
            WHERE e.first_name LIKE %s OR e.last_name LIKE %s OR e.email LIKE %s OR e.emp_id LIKE %s
            ORDER BY e.created_at DESC
        """
        like_pattern = f"%{search_query}%"
        cursor.execute(query, (like_pattern, like_pattern, like_pattern, like_pattern))
    else:
        query = """
            SELECT e.*, d.name as department_name 
            FROM employees e 
            LEFT JOIN departments d ON e.department_id = d.id 
            ORDER BY e.created_at DESC
        """
        cursor.execute(query)
        
    employees = cursor.fetchall()
    cursor.close()
    
    return render_template('employees/index.html', employees=employees, search_query=search_query)

@employee_bp.route('/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    if request.method == 'POST':
        # Retrieve form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form.get('phone')
        role = request.form['role']
        department_id = request.form.get('department_id') or None
        designation = request.form.get('designation')
        join_date = request.form.get('join_date') or None
        base_salary = request.form.get('base_salary') or None
        
        # Password handling
        password = request.form['password']
        hashed_password = generate_password_hash(password)
        
        emp_id = generate_emp_id()
        
        try:
            insert_query = """
                INSERT INTO employees 
                (emp_id, first_name, last_name, email, phone, password_hash, role, department_id, designation, join_date, base_salary) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(insert_query, (
                emp_id, first_name, last_name, email, phone, hashed_password, role, 
                department_id, designation, join_date, base_salary
            ))
            db.commit()
            flash('Employee added successfully!', 'success')
            return redirect(url_for('employee.index'))
        except Exception as e:
            flash(f'Error adding employee. Email might already exist. Details: {e}', 'error')
    
    # For GET request, fetch departments for the dropdown
    cursor.execute("SELECT id, name FROM departments ORDER BY name")
    departments = cursor.fetchall()
    cursor.close()
    
    return render_template('employees/add.html', departments=departments)

@employee_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    # Prevent editing the default admin account to avoid locking ourselves out
    if id == 1 and session.get('user_id') != 1:
        flash("You cannot edit the primary admin account.", 'error')
        return redirect(url_for('employee.index'))
        
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form.get('phone')
        role = request.form['role']
        department_id = request.form.get('department_id') or None
        designation = request.form.get('designation')
        join_date = request.form.get('join_date') or None
        base_salary = request.form.get('base_salary') or None
        
        password = request.form.get('password')
        
        try:
            if password: # If they typed a new password
                hashed_password = generate_password_hash(password)
                update_query = """
                    UPDATE employees 
                    SET first_name=%s, last_name=%s, email=%s, phone=%s, password_hash=%s, 
                        role=%s, department_id=%s, designation=%s, join_date=%s, base_salary=%s
                    WHERE id=%s
                """
                cursor.execute(update_query, (
                    first_name, last_name, email, phone, hashed_password, 
                    role, department_id, designation, join_date, base_salary, id
                ))
            else: # Keep existing password
                update_query = """
                    UPDATE employees 
                    SET first_name=%s, last_name=%s, email=%s, phone=%s, 
                        role=%s, department_id=%s, designation=%s, join_date=%s, base_salary=%s
                    WHERE id=%s
                """
                cursor.execute(update_query, (
                    first_name, last_name, email, phone, 
                    role, department_id, designation, join_date, base_salary, id
                ))
                
            db.commit()
            
            # If the user edited their own profile, update session name
            if session.get('user_id') == id:
                session['name'] = first_name
                
            flash('Employee updated successfully!', 'success')
            return redirect(url_for('employee.index'))
        except Exception as e:
            flash(f'Error updating employee. Details: {e}', 'error')
            
    # GET request: fetch employee and departments
    cursor.execute("SELECT * FROM employees WHERE id = %s", (id,))
    employee = cursor.fetchone()
    
    cursor.execute("SELECT id, name FROM departments ORDER BY name")
    departments = cursor.fetchall()
    
    cursor.close()
    
    if not employee:
        flash('Employee not found.', 'error')
        return redirect(url_for('employee.index'))
        
    return render_template('employees/edit.html', employee=employee, departments=departments)

@employee_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete(id):
    if id == session.get('user_id'):
        flash("You cannot delete your own account!", 'error')
        return redirect(url_for('employee.index'))
        
    if id == 1:
        flash("You cannot delete the primary admin account.", 'error')
        return redirect(url_for('employee.index'))

    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM employees WHERE id = %s", (id,))
    db.commit()
    cursor.close()
    
    flash('Employee deleted successfully!', 'success')
    return redirect(url_for('employee.index'))
