-- Create the database
CREATE DATABASE IF NOT EXISTS prompt_exploration;
USE prompt_exploration;

CREATE TABLE `User` (
  `UserID` int NOT NULL AUTO_INCREMENT,
  `Name` varchar(100) NOT NULL,
  `Email` varchar(100) NOT NULL,
  `Password` varchar(255) NOT NULL,
  PRIMARY KEY (`UserID`),
  UNIQUE KEY `Email` (`Email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `Task` (
  `TaskID` int NOT NULL AUTO_INCREMENT,
  `UserID` int NOT NULL,
  `Title` varchar(255) NOT NULL,
  `Status` varchar(50) NOT NULL,
  `Time` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`TaskID`),
  KEY `UserID` (`UserID`),
  CONSTRAINT `task_ibfk_1` FOREIGN KEY (`UserID`) REFERENCES `User` (`UserID`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `Prompt` (
  `PromptID` int NOT NULL AUTO_INCREMENT,
  `Content` text NOT NULL,
  `Type` varchar(50) NOT NULL,
  `Category` varchar(50) NOT NULL,
  `Time` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`PromptID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `Output` (
  `OutputID` int NOT NULL AUTO_INCREMENT,
  `TaskID` int NOT NULL,
  `Content` text NOT NULL,
  `Time` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`OutputID`),
  KEY `TaskID` (`TaskID`),
  CONSTRAINT `output_ibfk_1` FOREIGN KEY (`TaskID`) REFERENCES `Task` (`TaskID`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `Item` (
  `ItemID` int NOT NULL AUTO_INCREMENT,
  `Name` varchar(255) NOT NULL,
  `Description` text,
  PRIMARY KEY (`ItemID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `Tag` (
  `TagID` int NOT NULL AUTO_INCREMENT,
  `Tag` varchar(50) NOT NULL,
  PRIMARY KEY (`TagID`),
  UNIQUE KEY `Tag` (`Tag`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `Item_Tag` (
  `ItemID` int NOT NULL,
  `TagID` int NOT NULL,
  PRIMARY KEY (`ItemID`,`TagID`),
  KEY `TagID` (`TagID`),
  CONSTRAINT `item_tag_ibfk_1` FOREIGN KEY (`ItemID`) REFERENCES `Item` (`ItemID`) ON DELETE CASCADE,
  CONSTRAINT `item_tag_ibfk_2` FOREIGN KEY (`TagID`) REFERENCES `Tag` (`TagID`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `Rating` (
  `RatingID` int NOT NULL AUTO_INCREMENT,
  `UserID` int NOT NULL,
  `Target` varchar(50) NOT NULL,
  `TargetID` int NOT NULL,
  `Score` int NOT NULL,
  `Time` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`RatingID`),
  KEY `UserID` (`UserID`),
  CONSTRAINT `rating_ibfk_1` FOREIGN KEY (`UserID`) REFERENCES `User` (`UserID`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `Task_Prompt` (
  `TaskID` int NOT NULL,
  `PromptID` int NOT NULL,
  PRIMARY KEY (`TaskID`,`PromptID`),
  KEY `PromptID` (`PromptID`),
  CONSTRAINT `task_prompt_ibfk_1` FOREIGN KEY (`TaskID`) REFERENCES `Task` (`TaskID`) ON DELETE CASCADE,
  CONSTRAINT `task_prompt_ibfk_2` FOREIGN KEY (`PromptID`) REFERENCES `Prompt` (`PromptID`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

