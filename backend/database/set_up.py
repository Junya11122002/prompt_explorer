import mysql.connector
from mysql.connector import Error
import getpass

def setup_database():
    """Set up the simplified database schema"""
    print("MySQL Simplified Database Setup")
    print("===============================")
    
    # Get MySQL connection details
    host = input("Enter MySQL host (default: localhost): ") or "localhost"
    user = input("Enter MySQL username (default: root): ") or "root"
    password = getpass.getpass("Enter MySQL password: ")
    
    try:
        # Connect to the MySQL server (without specifying a database)
        connection = mysql.connector.connect(
            host=host,
            user=user,
            password=password
        )
        
        print("Connected to MySQL server successfully")
        
        # Create a cursor
        cursor = connection.cursor()
        
        # Create database if it doesn't exist
        cursor.execute("DROP DATABASE IF EXISTS prompt_exploration")
        cursor.execute("CREATE DATABASE prompt_exploration")
        print("Database 'prompt_exploration' created")
        
        # Switch to the database
        cursor.execute("USE prompt_exploration")
        print("Using database 'prompt_exploration'")
        
        # Create tables
        print("\nCreating tables...")
        
        # User table
        cursor.execute("""
        CREATE TABLE User (
            UserID INT AUTO_INCREMENT PRIMARY KEY,
            Name VARCHAR(100) NOT NULL,
            Email VARCHAR(100) NOT NULL UNIQUE,
            Password VARCHAR(255) NOT NULL
        )
        """)
        print("Table 'User' created")
        
        # Task table
        cursor.execute("""
        CREATE TABLE Task (
            TaskID INT AUTO_INCREMENT PRIMARY KEY,
            UserID INT NOT NULL,
            Title VARCHAR(255) NOT NULL,
            Status VARCHAR(50) NOT NULL,
            Time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (UserID) REFERENCES User(UserID) ON DELETE CASCADE
        )
        """)
        print("Table 'Task' created")
        
        # Prompt table
        cursor.execute("""
        CREATE TABLE Prompt (
            PromptID INT AUTO_INCREMENT PRIMARY KEY,
            Content TEXT NOT NULL,
            Type VARCHAR(50) NOT NULL,
            Category VARCHAR(50) NOT NULL,
            Time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        print("Table 'Prompt' created")
        
        # Output table
        cursor.execute("""
        CREATE TABLE Output (
            OutputID INT AUTO_INCREMENT PRIMARY KEY,
            TaskID INT NOT NULL,
            Content TEXT NOT NULL,
            Time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (TaskID) REFERENCES Task(TaskID) ON DELETE CASCADE
        )
        """)
        print("Table 'Output' created")
        
        # Item table
        cursor.execute("""
        CREATE TABLE Item (
            ItemID INT AUTO_INCREMENT PRIMARY KEY,
            Name VARCHAR(255) NOT NULL,
            Description TEXT
        )
        """)
        print("Table 'Item' created")
        
        # Tag table
        cursor.execute("""
        CREATE TABLE Tag (
            TagID INT AUTO_INCREMENT PRIMARY KEY,
            Tag VARCHAR(50) NOT NULL UNIQUE
        )
        """)
        print("Table 'Tag' created")
        
        # Item_Tag junction table
        cursor.execute("""
        CREATE TABLE Item_Tag (
            ItemID INT NOT NULL,
            TagID INT NOT NULL,
            PRIMARY KEY (ItemID, TagID),
            FOREIGN KEY (ItemID) REFERENCES Item(ItemID) ON DELETE CASCADE,
            FOREIGN KEY (TagID) REFERENCES Tag(TagID) ON DELETE CASCADE
        )
        """)
        print("Table 'Item_Tag' created")
        
        # Rating table
        cursor.execute("""
        CREATE TABLE Rating (
            RatingID INT AUTO_INCREMENT PRIMARY KEY,
            UserID INT NOT NULL,
            Target VARCHAR(50) NOT NULL,
            TargetID INT NOT NULL,
            Score INT NOT NULL,
            Time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (UserID) REFERENCES User(UserID) ON DELETE CASCADE
        )
        """)
        print("Table 'Rating' created")
        
        # Task_Prompt junction table for the relationships
        cursor.execute("""
        CREATE TABLE Task_Prompt (
            TaskID INT NOT NULL,
            PromptID INT NOT NULL,
            PRIMARY KEY (TaskID, PromptID),
            FOREIGN KEY (TaskID) REFERENCES Task(TaskID) ON DELETE CASCADE,
            FOREIGN KEY (PromptID) REFERENCES Prompt(PromptID) ON DELETE CASCADE
        )
        """)
        print("Table 'Task_Prompt' created")
        
        # Commit the changes
        connection.commit()
        print("\nAll changes committed to the database")
        
        # Check what tables we have now
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]
        print(f"\nTables in the database: {tables}")
        
        print("\nSimplified database setup completed successfully!")
        
        # Create a SQL export file for sharing
        print("\nCreating SQL export file...")
        
        # Export the schema to a file
        with open("simplified_schema.sql", "w") as f:
            f.write("-- Create the database\n")
            f.write("CREATE DATABASE IF NOT EXISTS prompt_exploration;\n")
            f.write("USE prompt_exploration;\n\n")
            
            # Get the create statements for each table
            tables = [
                "User", "Task", "Prompt", "Output", "Item", 
                "Tag", "Item_Tag", "Rating", "Task_Prompt"
            ]
            
            for table in tables:
                cursor.execute(f"SHOW CREATE TABLE {table}")
                create_statement = cursor.fetchone()[1]
                f.write(f"{create_statement};\n\n")
        
        print(f"Schema exported to simplified_schema.sql")
        
    except Error as e:
        print(f"Error: {e}")
    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()
            print("MySQL connection closed")

if __name__ == "__main__":
    setup_database()