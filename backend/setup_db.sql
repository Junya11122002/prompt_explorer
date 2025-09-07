-- Create the database
CREATE DATABASE IF NOT EXISTS prompt_exploration;
USE prompt_exploration;

-- Create user table
CREATE TABLE IF NOT EXISTS User (
    UserID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Password VARCHAR(255) NOT NULL,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create a new user with password
CREATE USER IF NOT EXISTS 'prompt_user'@'localhost' IDENTIFIED BY 'prompt_password';
GRANT ALL PRIVILEGES ON prompt_exploration.* TO 'prompt_user'@'localhost';
FLUSH PRIVILEGES;
