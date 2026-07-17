import mysql.connector
from flask import current_app, g

def get_db():
    """
    Establish a connection to the MySQL database.
    Uses Flask's 'g' object to reuse the connection within a single request.
    """
    if 'db' not in g:
        g.db = mysql.connector.connect(
            host=current_app.config['MYSQL_HOST'],
            user=current_app.config['MYSQL_USER'],
            password=current_app.config['MYSQL_PASSWORD'],
            database=current_app.config['MYSQL_DB']
        )
    return g.db

def close_db(e=None):
    """
    Close the database connection at the end of the request.
    """
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_app(app):
    """
    Register the close_db function with the Flask app so it runs after every request.
    """
    app.teardown_appcontext(close_db)
