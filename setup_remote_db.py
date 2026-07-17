import mysql.connector

def setup_remote_db():
    print("Connecting to remote Clever Cloud database...")
    try:
        db = mysql.connector.connect(
            host="bsuizttdro6p4zqczdu4-mysql.services.clever-cloud.com",
            user="uvmciivjstevd6ag",
            password="tMGo1mqZwRvgZ0Bw8K79",
            database="bsuizttdro6p4zqczdu4"
        )
        cursor = db.cursor()
        
        print("Connected successfully! Reading schema.sql...")
        with open('schema.sql', 'r') as file:
            sql_script = file.read()
            
        # Execute each statement separated by semicolon
        # However, some statements might contain semicolons inside strings. 
        # A simpler way for this specific schema:
        statements = sql_script.split(';')
        
        for statement in statements:
            if statement.strip():
                # Clever Cloud free tier doesn't allow CREATE DATABASE, 
                # so we skip the first two lines of schema.sql if they exist
                if "CREATE DATABASE" in statement.upper() or "USE " in statement.upper():
                    continue
                try:
                    cursor.execute(statement)
                except Exception as e:
                    print(f"Error executing statement: {e}")
                    
        db.commit()
        print("Remote database tables created successfully!")
        
    except Exception as e:
        print(f"Connection failed: {e}")
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'db' in locals(): db.close()

if __name__ == "__main__":
    setup_remote_db()
