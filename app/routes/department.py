from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import get_db
from app.routes.dashboard import login_required

department_bp = Blueprint('department', __name__, url_prefix='/departments')

# Concept: CRUD Operations.
# C: Create (Add Department)
# R: Read (View Departments)
# U: Update (Edit Department)
# D: Delete (Delete Department)

def admin_required(f):
    """Decorator to ensure only admins can access department management"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function

@department_bp.route('/')
@login_required
@admin_required
def index():
    # READ: Get all departments. Also handle search functionality.
    search_query = request.args.get('search', '')
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    if search_query:
        # Search by name using LIKE
        query = "SELECT * FROM departments WHERE name LIKE %s ORDER BY created_at DESC"
        cursor.execute(query, (f"%{search_query}%",))
    else:
        cursor.execute("SELECT * FROM departments ORDER BY created_at DESC")
        
    departments = cursor.fetchall()
    cursor.close()
    
    return render_template('departments/index.html', departments=departments, search_query=search_query)

@department_bp.route('/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add():
    # CREATE: Add a new department
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        
        db = get_db()
        cursor = db.cursor()
        
        try:
            cursor.execute("INSERT INTO departments (name, description) VALUES (%s, %s)", (name, description))
            db.commit()
            flash('Department added successfully!', 'success')
            return redirect(url_for('department.index'))
        except Exception as e:
            # Handle duplicate name error (MySQL error 1062)
            flash('Error: Department name might already exist.', 'error')
        finally:
            cursor.close()
            
    return render_template('departments/add.html')

@department_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(id):
    # UPDATE: Edit existing department
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        
        try:
            cursor.execute("UPDATE departments SET name=%s, description=%s WHERE id=%s", (name, description, id))
            db.commit()
            flash('Department updated successfully!', 'success')
            return redirect(url_for('department.index'))
        except Exception as e:
            flash('Error updating department.', 'error')
    
    # GET method: fetch current data to populate form
    cursor.execute("SELECT * FROM departments WHERE id = %s", (id,))
    department = cursor.fetchone()
    cursor.close()
    
    if not department:
        flash('Department not found.', 'error')
        return redirect(url_for('department.index'))
        
    return render_template('departments/edit.html', department=department)

@department_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete(id):
    # DELETE: Remove department
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM departments WHERE id = %s", (id,))
    db.commit()
    cursor.close()
    
    flash('Department deleted successfully!', 'success')
    return redirect(url_for('department.index'))
