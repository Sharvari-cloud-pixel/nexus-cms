from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import get_db
from app.routes.dashboard import login_required
from app.routes.department import admin_required
from datetime import datetime

project_bp = Blueprint('project', __name__, url_prefix='/projects')

@project_bp.route('/')
@login_required
@admin_required
def index():
    search_query = request.args.get('search', '')
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    if search_query:
        query = "SELECT * FROM projects WHERE title LIKE %s ORDER BY created_at DESC"
        cursor.execute(query, (f"%{search_query}%",))
    else:
        cursor.execute("SELECT * FROM projects ORDER BY created_at DESC")
        
    projects = cursor.fetchall()
    
    # Let's also fetch how many employees are assigned to each project
    for proj in projects:
        cursor.execute("SELECT COUNT(*) as count FROM employee_projects WHERE project_id = %s", (proj['id'],))
        proj['assigned_count'] = cursor.fetchone()['count']
        
    cursor.close()
    
    return render_template('projects/index.html', projects=projects, search_query=search_query)

@project_bp.route('/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        start_date = request.form.get('start_date') or None
        end_date = request.form.get('end_date') or None
        status = request.form['status']
        
        db = get_db()
        cursor = db.cursor()
        
        try:
            query = "INSERT INTO projects (title, description, start_date, end_date, status) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(query, (title, description, start_date, end_date, status))
            db.commit()
            flash('Project created successfully!', 'success')
            return redirect(url_for('project.index'))
        except Exception as e:
            flash(f'Error creating project: {e}', 'error')
        finally:
            cursor.close()
            
    return render_template('projects/add.html')

@project_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        start_date = request.form.get('start_date') or None
        end_date = request.form.get('end_date') or None
        status = request.form['status']
        
        try:
            query = "UPDATE projects SET title=%s, description=%s, start_date=%s, end_date=%s, status=%s WHERE id=%s"
            cursor.execute(query, (title, description, start_date, end_date, status, id))
            db.commit()
            flash('Project updated successfully!', 'success')
            return redirect(url_for('project.index'))
        except Exception as e:
            flash(f'Error updating project: {e}', 'error')
            
    cursor.execute("SELECT * FROM projects WHERE id = %s", (id,))
    project = cursor.fetchone()
    cursor.close()
    
    if not project:
        flash('Project not found.', 'error')
        return redirect(url_for('project.index'))
        
    return render_template('projects/edit.html', project=project)

@project_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM projects WHERE id = %s", (id,))
    db.commit()
    cursor.close()
    
    flash('Project deleted successfully!', 'success')
    return redirect(url_for('project.index'))

@project_bp.route('/assign/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def assign(id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    if request.method == 'POST':
        # Get list of employee IDs selected in the form
        employee_ids = request.form.getlist('employee_ids')
        
        try:
            # Concept: To update assignments easily, we clear existing ones and re-insert the checked ones
            cursor.execute("DELETE FROM employee_projects WHERE project_id = %s", (id,))
            
            today = datetime.today().strftime('%Y-%m-%d')
            for emp_id in employee_ids:
                cursor.execute("INSERT INTO employee_projects (employee_id, project_id, assigned_date) VALUES (%s, %s, %s)", 
                              (emp_id, id, today))
                
            db.commit()
            flash('Project assignments updated successfully!', 'success')
            return redirect(url_for('project.index'))
        except Exception as e:
            flash(f'Error assigning employees: {e}', 'error')
    
    # GET Request: Fetch Project details
    cursor.execute("SELECT * FROM projects WHERE id = %s", (id,))
    project = cursor.fetchone()
    
    if not project:
        cursor.close()
        flash('Project not found.', 'error')
        return redirect(url_for('project.index'))
        
    # Fetch all employees
    cursor.execute("SELECT id, first_name, last_name, emp_id, role FROM employees ORDER BY first_name")
    all_employees = cursor.fetchall()
    
    # Fetch currently assigned employees to pre-check checkboxes
    cursor.execute("SELECT employee_id FROM employee_projects WHERE project_id = %s", (id,))
    assigned_records = cursor.fetchall()
    assigned_ids = [record['employee_id'] for record in assigned_records]
    
    cursor.close()
    
    return render_template('projects/assign.html', project=project, all_employees=all_employees, assigned_ids=assigned_ids)

@project_bp.route('/my-projects')
@login_required
def my_projects():
    user_id = session.get('user_id')
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    query = """
        SELECT p.*, ep.assigned_date 
        FROM projects p
        JOIN employee_projects ep ON p.id = ep.project_id
        WHERE ep.employee_id = %s
        ORDER BY p.end_date ASC
    """
    cursor.execute(query, (user_id,))
    projects = cursor.fetchall()
    cursor.close()
    
    return render_template('projects/my_projects.html', projects=projects)
