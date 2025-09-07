-- Create the database
CREATE DATABASE IF NOT EXISTS prompt_exploration;
USE prompt_exploration;

-- User table for authentication and identification
CREATE TABLE User (
    UserID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Password VARCHAR(255) NOT NULL
);

-- Task table for tracking user's prompt engineering sessions
CREATE TABLE Task (
    TaskID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT NOT NULL,
    Title VARCHAR(255) NOT NULL,
    Status VARCHAR(50) NOT NULL,
    Time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (UserID) REFERENCES User(UserID) ON DELETE CASCADE
);

-- Prompt table to store prompts
CREATE TABLE Prompt (
    PromptID INT AUTO_INCREMENT PRIMARY KEY,
    Content TEXT NOT NULL,
    Type VARCHAR(50) NOT NULL,
    Category VARCHAR(50) NOT NULL,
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

-- Item table for managing items
CREATE TABLE Item (
    ItemID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(255) NOT NULL,
    Description TEXT
);

-- Tag table for categorizing items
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

-- Rating table for user feedback
CREATE TABLE Rating (
    RatingID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT NOT NULL,
    Target VARCHAR(50) NOT NULL,
    TargetID INT NOT NULL,
    Score INT NOT NULL,
    Time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (UserID) REFERENCES User(UserID) ON DELETE CASCADE
);

-- Task_Prompt junction table to associate prompts with tasks (for task-has-prompt and prompt-has-task relationships)
CREATE TABLE Task_Prompt (
    TaskID INT NOT NULL,
    PromptID INT NOT NULL,
    PRIMARY KEY (TaskID, PromptID),
    FOREIGN KEY (TaskID) REFERENCES Task(TaskID) ON DELETE CASCADE,
    FOREIGN KEY (PromptID) REFERENCES Prompt(PromptID) ON DELETE CASCADE
);