import mysql.connector

def setup_database():
    try:
        # Connect to MySQL server without database first
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password=""
        )
        cursor = conn.cursor()
        
        # Read the schema.sql file
        with open('schema.sql', 'r') as file:
            sql_script = file.read()
            
        # Execute each statement in the script
        for statement in sql_script.split(';'):
            if statement.strip():
                cursor.execute(statement)
                
        conn.commit()
        print("Database and tables created successfully!")
        
        # We can also add an initial admin user here
        # First check if admin exists
        cursor.execute("USE company_management")
        cursor.execute("SELECT * FROM employees WHERE email='admin@company.com'")
        if not cursor.fetchone():
            # Create a default admin user (password is 'admin123' hashed)
            from werkzeug.security import generate_password_hash
            hashed_pw = generate_password_hash('admin123')
            insert_admin = """
            INSERT INTO employees (emp_id, first_name, last_name, email, password_hash, role, join_date)
            VALUES ('EMP-001', 'System', 'Admin', 'admin@company.com', %s, 'admin', CURDATE())
            """
            cursor.execute(insert_admin, (hashed_pw,))
            conn.commit()
            print("Default admin user created: admin@company.com / admin123")
            
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error setting up database: {e}")

if __name__ == "__main__":
    setup_database()
