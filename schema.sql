-- Task 2: Database Creation
-- Run this in MySQL Workbench, phpMyAdmin, psql, or the mysql/psql CLI.
-- (If you're using SQLite via the Flask app, you don't need this file —
--  app.py creates the table automatically. This is for a real DB server.)

CREATE DATABASE IF NOT EXISTS obituary_platform;
USE obituary_platform;

CREATE TABLE IF NOT EXISTS obituaries (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    name             VARCHAR(100)  NOT NULL,
    date_of_birth    DATE,
    date_of_death    DATE,
    content          TEXT          NOT NULL,
    author           VARCHAR(100)  NOT NULL,
    submission_date  DATETIME      DEFAULT CURRENT_TIMESTAMP,
    slug             VARCHAR(255)  NOT NULL UNIQUE
);



