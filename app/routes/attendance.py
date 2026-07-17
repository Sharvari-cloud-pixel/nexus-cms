from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import get_db
from app.routes.dashboard import login_required
from app.routes.department import admin_required
from datetime import datetime

attendance_bp = Blueprint('attendance', __name__, url_prefix='/attendance')

@attendance_bp.route('/')
@login_required
@admin_required
def index():
    # Admin view to see all attendance records, optionally filtered by date
    filter_date = request.args.get('date', datetime.today().strftime('%Y-%m-%d'))
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    query = """
        SELECT a.*, e.first_name, e.last_name, e.emp_id 
        FROM attendance a
        JOIN employees e ON a.employee_id = e.id
        WHERE a.date = %s
        ORDER BY a.time_in DESC
    """
    cursor.execute(query, (filter_date,))
    records = cursor.fetchall()
    cursor.close()
    
    return render_template('attendance/index.html', records=records, filter_date=filter_date)

@attendance_bp.route('/mark', methods=['GET', 'POST'])
@login_required
def mark():
    # Employee view to punch in / punch out
    user_id = session.get('user_id')
    today = datetime.today().strftime('%Y-%m-%d')
    now = datetime.now().strftime('%H:%M:%S')
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    # Check if a record already exists for today
    cursor.execute("SELECT * FROM attendance WHERE employee_id = %s AND date = %s", (user_id, today))
    record = cursor.fetchone()
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        try:
            if action == 'punch_in':
                if record:
                    flash("You have already punched in today.", "error")
                else:
                    cursor.execute("INSERT INTO attendance (employee_id, date, time_in, status) VALUES (%s, %s, %s, 'Present')", 
                                   (user_id, today, now))
                    db.commit()
                    flash("Punched In Successfully!", "success")
                    
            elif action == 'punch_out':
                if not record:
                    flash("You need to punch in first.", "error")
                elif record['time_out']:
                    flash("You have already punched out today.", "error")
                else:
                    cursor.execute("UPDATE attendance SET time_out = %s WHERE id = %s", (now, record['id']))
                    db.commit()
                    flash("Punched Out Successfully!", "success")
            
            return redirect(url_for('attendance.mark'))
            
        except Exception as e:
            flash(f"An error occurred: {e}", "error")
            
    cursor.close()
    
    # Render the mark attendance page, passing the current record so we can toggle the buttons
    return render_template('attendance/mark.html', record=record)
