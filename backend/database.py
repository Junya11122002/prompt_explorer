import mysql.connector
from flask import g
from config import DB_CONFIG

def get_db():
    """Get a database connection, reusing it if available in the current context"""
    if 'db' not in g:
        g.db = mysql.connector.connect(**DB_CONFIG)
    return g.db

def close_db(e=None):
    """Close the database connection if it exists"""
    db = g.pop('db', None)
    if db is not None:
        db.close()
