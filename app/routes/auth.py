from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from app.models import get_db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def home():
    # If user is already logged in, redirect them to dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard.index'))
    return render_template('home.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # If they submit the login form
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        db = get_db()
        cursor = db.cursor(dictionary=True) # dictionary=True makes rows behave like Python dictionaries
        
        # Security: Using parameterized query (%s) prevents SQL Injection
        cursor.execute("SELECT * FROM employees WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        
        if user and check_password_hash(user['password_hash'], password):
            # Login successful! Store data in Flask session (cookies)
            session['user_id'] = user['id']
            session['role'] = user['role']
            session['name'] = user['first_name']
            
            return redirect(url_for('dashboard.index'))
        else:
            flash('Invalid email or password', 'error')
            
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    # Clear the session data to log out the user
    session.clear()
    return redirect(url_for('auth.home'))

