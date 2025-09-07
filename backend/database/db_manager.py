import mysql.connector
from mysql.connector import Error

class DatabaseManager:
    def __init__(self, host="localhost", user="root", password="", database="prompt_exploration"):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        
    def connect(self):
        """Connect to MySQL database"""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            if self.connection.is_connected():
                print(f"Connected to MySQL database '{self.database}'")
                return True
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return False
    
    def create_database(self):
        """Create the database if it doesn't exist"""
        try:
            conn = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password
            )
            cursor = conn.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
            cursor.close()
            conn.close()
            print(f"Database '{self.database}' created or already exists")
            return True
        except Error as e:
            print(f"Error creating database: {e}")
            return False
    
    def execute_script(self, script_path):
        """Execute an SQL script file"""
        try:
            # First create the database
            self.create_database()
            
            # Connect to the database
            if not self.connect():
                return False
                
            cursor = self.connection.cursor()
            
            # Read the SQL script
            with open(script_path, 'r') as file:
                sql_script = file.read()
            
            # Execute each statement in the script
            for statement in sql_script.split(';'):
                if statement.strip():
                    cursor.execute(statement + ';')
            
            self.connection.commit()
            cursor.close()
            print(f"Script {script_path} executed successfully")
            return True
        except Error as e:
            print(f"Error executing script: {e}")
            return False
        finally:
            if self.connection and self.connection.is_connected():
                self.connection.close()
                
    def query(self, query, params=None):
        """Execute a query and return results"""
        try:
            if not self.connect():
                return None
                
            cursor = self.connection.cursor(dictionary=True)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
                
            results = cursor.fetchall()
            cursor.close()
            return results
        except Error as e:
            print(f"Error executing query: {e}")
            return None
        finally:
            if self.connection and self.connection.is_connected():
                self.connection.close()
                
    def execute(self, query, params=None):
        """Execute a query without returning results"""
        try:
            if not self.connect():
                return False
                
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
                
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error executing query: {e}")
            return False
        finally:
            if self.connection and self.connection.is_connected():
                self.connection.close()