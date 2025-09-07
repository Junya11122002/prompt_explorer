#!/bin/bash

# Create the database directory if it doesn't exist
mkdir -p database

# Create the schema.sql file
cat > database/schema.sql << 'EOF'
-- Create the database
CREATE DATABASE IF NOT EXISTS prompt_exploration;
USE prompt_exploration;

-- User table for authentication and identification
CREATE TABLE User (
    UserID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Password VARCHAR(255) NOT NULL,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UpdatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Task table for tracking user's prompt engineering sessions
CREATE TABLE Task (
    TaskID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT NOT NULL,
    Title VARCHAR(255) NOT NULL,
    Status ENUM('new', 'in_progress', 'completed', 'archived') DEFAULT 'new',
    Time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (UserID) REFERENCES User(UserID) ON DELETE CASCADE
);

-- Prompt table to store both primary and complementary prompts
CREATE TABLE Prompt (
    PromptID INT AUTO_INCREMENT PRIMARY KEY,
    Content TEXT NOT NULL,
    Type ENUM('primary', 'complementary') NOT NULL,
    Category VARCHAR(50) NOT NULL,  -- For complementary: persona, intent, location, etc.
    Time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Output table to store LLM responses
CREATE TABLE Output (
    OutputID INT AUTO_INCREMENT PRIMARY KEY,
    TaskID INT NOT NULL,
    Content TEXT NOT NULL,
    Time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (TaskID) REFERENCES Task(TaskID) ON DELETE CASCADE
);

-- Item table for managing prompt ensembles
CREATE TABLE Item (
    ItemID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(255) NOT NULL,
    Description TEXT
);

-- Tag table for categorizing and filtering prompts
CREATE TABLE Tag (
    TagID INT AUTO_INCREMENT PRIMARY KEY,
    Tag VARCHAR(50) NOT NULL UNIQUE
);

-- Item-Tag junction table for many-to-many relationship
CREATE TABLE Item_Tag (
    ItemID INT NOT NULL,
    TagID INT NOT NULL,
    PRIMARY KEY (ItemID, TagID),
    FOREIGN KEY (ItemID) REFERENCES Item(ItemID) ON DELETE CASCADE,
    FOREIGN KEY (TagID) REFERENCES Tag(TagID) ON DELETE CASCADE
);

-- Rating table for user feedback on prompts, outputs, etc.
CREATE TABLE Rating (
    RatingID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT NOT NULL,
    Target ENUM('prompt', 'output', 'item') NOT NULL,
    TargetID INT NOT NULL,
    Score INT NOT NULL CHECK (Score BETWEEN 1 AND 5),
    Time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (UserID) REFERENCES User(UserID) ON DELETE CASCADE
);

-- Additional tables to support the prompt ensemble exploration framework

-- Task_Prompt junction table to associate prompts with tasks
CREATE TABLE Task_Prompt (
    TaskID INT NOT NULL,
    PromptID INT NOT NULL,
    IsActive BOOLEAN DEFAULT TRUE,
    PRIMARY KEY (TaskID, PromptID),
    FOREIGN KEY (TaskID) REFERENCES Task(TaskID) ON DELETE CASCADE,
    FOREIGN KEY (PromptID) REFERENCES Prompt(PromptID) ON DELETE CASCADE
);

-- PromptEnsemble table to store collections of complementary prompts
CREATE TABLE PromptEnsemble (
    EnsembleID INT AUTO_INCREMENT PRIMARY KEY,
    PrimaryPromptID INT NOT NULL,
    Name VARCHAR(255),
    RelevanceScore FLOAT DEFAULT 0,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (PrimaryPromptID) REFERENCES Prompt(PromptID) ON DELETE CASCADE
);

-- EnsembleComponent table to associate complementary prompts with ensembles
CREATE TABLE EnsembleComponent (
    EnsembleID INT NOT NULL,
    ComplementaryPromptID INT NOT NULL,
    TypeOrder INT NOT NULL,  -- For sequencing complementary prompts
    PRIMARY KEY (EnsembleID, ComplementaryPromptID),
    FOREIGN KEY (EnsembleID) REFERENCES PromptEnsemble(EnsembleID) ON DELETE CASCADE,
    FOREIGN KEY (ComplementaryPromptID) REFERENCES Prompt(PromptID) ON DELETE CASCADE
);

-- TypePriority table to store visual order of priority for users
CREATE TABLE TypePriority (
    UserID INT NOT NULL,
    Category VARCHAR(50) NOT NULL,
    Priority INT NOT NULL,
    PRIMARY KEY (UserID, Category),
    FOREIGN KEY (UserID) REFERENCES User(UserID) ON DELETE CASCADE
);

-- Create indexes for better query performance
CREATE INDEX idx_prompt_type_category ON Prompt(Type, Category);
CREATE INDEX idx_task_user ON Task(UserID);
CREATE INDEX idx_rating_target ON Rating(Target, TargetID);
CREATE INDEX idx_ensemble_score ON PromptEnsemble(RelevanceScore);

-- Create a view for easy access to complete prompt ensembles
CREATE VIEW CompleteEnsembleView AS
SELECT 
    pe.EnsembleID,
    pp.PromptID AS PrimaryPromptID,
    pp.Content AS PrimaryPrompt,
    GROUP_CONCAT(CONCAT(cp.Category, ': ', cp.Content) ORDER BY ec.TypeOrder SEPARATOR ' | ') AS ComplementaryPrompts,
    pe.RelevanceScore
FROM 
    PromptEnsemble pe
JOIN 
    Prompt pp ON pe.PrimaryPromptID = pp.PromptID
LEFT JOIN 
    EnsembleComponent ec ON pe.EnsembleID = ec.EnsembleID
LEFT JOIN 
    Prompt cp ON ec.ComplementaryPromptID = cp.PromptID
GROUP BY 
    pe.EnsembleID;

-- Create a view for user task statistics
CREATE VIEW UserTaskStats AS
SELECT 
    u.UserID,
    u.Name,
    COUNT(DISTINCT t.TaskID) AS TotalTasks,
    SUM(CASE WHEN t.Status = 'completed' THEN 1 ELSE 0 END) AS CompletedTasks,
    COUNT(DISTINCT tp.PromptID) AS TotalPromptsUsed,
    COUNT(DISTINCT o.OutputID) AS TotalOutputsGenerated,
    AVG(r.Score) AS AverageRating
FROM 
    User u
LEFT JOIN 
    Task t ON u.UserID = t.UserID
LEFT JOIN 
    Task_Prompt tp ON t.TaskID = tp.TaskID
LEFT JOIN 
    Output o ON t.TaskID = o.TaskID
LEFT JOIN 
    Rating r ON r.UserID = u.UserID
GROUP BY 
    u.UserID;
EOF

echo "Schema file created at database/schema.sql"

# Create a Python script to connect to MySQL
cat > database/db_manager.py << 'EOF'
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

# Example usage
if __name__ == "__main__":
    # Create a database manager
    db = DatabaseManager(
        host="localhost",
        user="root",  # Replace with your MySQL username
        password="",  # Replace with your MySQL password
        database="prompt_exploration"
    )
    
    # Execute the schema script
    db.execute_script("database/schema.sql")
    
    # Test query
    users = db.query("SELECT * FROM User")
    print(f"Users in database: {users}")
EOF

# Create a setup script
cat > setup_database.py << 'EOF'
from database.db_manager import DatabaseManager
import getpass

def main():
    print("MySQL Database Setup for Prompt Ensemble Exploration")
    print("===================================================")
    
    # Get MySQL connection details
    host = input("Enter MySQL host (default: localhost): ") or "localhost"
    user = input("Enter MySQL username (default: root): ") or "root"
    password = getpass.getpass("Enter MySQL password: ")
    
    # Create database manager
    db = DatabaseManager(
        host=host,
        user=user,
        password=password,
        database="prompt_exploration"
    )
    
    # Execute the schema script
    if db.execute_script("database/schema.sql"):
        print("\nDatabase setup completed successfully!")
        print("You can now use the application with the following settings:")
        print(f"  Host: {host}")
        print(f"  Username: {user}")
        print(f"  Database: prompt_exploration")
    else:
        print("\nDatabase setup failed. Please check the error messages above.")

if __name__ == "__main__":
    main()
EOF

# Add MySQL-connector to requirements.txt if it doesn't exist
if ! grep -q "mysql-connector-python" requirements.txt; then
    echo "mysql-connector-python>=8.0.26" >> requirements.txt
    echo "Added mysql-connector-python to requirements.txt"
fi

echo "Setup complete! Run the following command to set up your database:"
echo "python setup_database.py"