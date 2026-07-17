from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import get_db
from app.routes.dashboard import login_required
from app.routes.department import admin_required

leave_bp = Blueprint('leave', __name__, url_prefix='/leaves')

@leave_bp.route('/apply', methods=['GET', 'POST'])
@login_required
def apply():
    if request.method == 'POST':
        leave_type = request.form['leave_type']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        reason = request.form['reason']
        user_id = session.get('user_id')
        
        db = get_db()
        cursor = db.cursor()
        
        try:
            query = """
                INSERT INTO leaves (employee_id, leave_type, start_date, end_date, reason, status) 
                VALUES (%s, %s, %s, %s, %s, 'Pending')
            """
            cursor.execute(query, (user_id, leave_type, start_date, end_date, reason))
            db.commit()
            flash("Leave application submitted successfully!", "success")
            return redirect(url_for('leave.my_leaves'))
        except Exception as e:
            flash(f"Error submitting leave: {e}", "error")
        finally:
            cursor.close()
            
    return render_template('leaves/apply.html')

@leave_bp.route('/my-leaves')
@login_required
def my_leaves():
    user_id = session.get('user_id')
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM leaves WHERE employee_id = %s ORDER BY created_at DESC", (user_id,))
    leaves = cursor.fetchall()
    cursor.close()
    
    return render_template('leaves/my_leaves.html', leaves=leaves)

@leave_bp.route('/manage')
@login_required
@admin_required
def manage():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    query = """
        SELECT l.*, e.first_name, e.last_name, e.emp_id 
        FROM leaves l
        JOIN employees e ON l.employee_id = e.id
        ORDER BY 
            CASE WHEN l.status = 'Pending' THEN 1 ELSE 2 END,
            l.created_at DESC
    """
    cursor.execute(query)
    leaves = cursor.fetchall()
    cursor.close()
    
    return render_template('leaves/manage.html', leaves=leaves)

@leave_bp.route('/action/<int:id>', methods=['POST'])
@login_required
@admin_required
def action(id):
    status = request.form.get('status')
    
    if status not in ['Approved', 'Rejected']:
        flash("Invalid status action.", "error")
        return redirect(url_for('leave.manage'))
        
    db = get_db()
    cursor = db.cursor()
    
    try:
        cursor.execute("UPDATE leaves SET status = %s WHERE id = %s", (status, id))
        db.commit()
        flash(f"Leave {status.lower()} successfully.", "success")
    except Exception as e:
        flash(f"Error updating leave status: {e}", "error")
    finally:
        cursor.close()
        
    return redirect(url_for('leave.manage'))
