import mysql.connector
from config import Config

def fix_database():
    try:
        db = mysql.connector.connect(
            host=Config.MYSQL_HOST,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DB
        )
        cursor = db.cursor()
        
        # Fix Attendance table
        try:
            cursor.execute("ALTER TABLE attendance DROP COLUMN mark_time")
        except: pass
        
        try:
            cursor.execute("ALTER TABLE attendance ADD COLUMN time_in TIME")
        except: pass
        
        try:
            cursor.execute("ALTER TABLE attendance ADD COLUMN time_out TIME")
        except: pass

        # Fix Leaves table
        try:
            cursor.execute("ALTER TABLE leaves CHANGE COLUMN applied_on created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        except: pass

        # Fix Payroll table
        try:
            cursor.execute("ALTER TABLE payroll DROP INDEX unique_payroll")
        except: pass
        try:
            cursor.execute("ALTER TABLE payroll DROP COLUMN month")
        except: pass
        try:
            cursor.execute("ALTER TABLE payroll DROP COLUMN year")
        except: pass
        
        try:
            cursor.execute("ALTER TABLE payroll ADD COLUMN month_year VARCHAR(7) NOT NULL AFTER employee_id")
        except: pass
        
        try:
            cursor.execute("ALTER TABLE payroll CHANGE COLUMN bonus bonuses DECIMAL(10, 2) DEFAULT 0.00")
        except: pass
        
        try:
            cursor.execute("ALTER TABLE payroll ADD UNIQUE KEY unique_payroll (employee_id, month_year)")
        except: pass

        db.commit()
        print("Database schema successfully updated!")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'db' in locals(): db.close()

if __name__ == "__main__":
    fix_database()
