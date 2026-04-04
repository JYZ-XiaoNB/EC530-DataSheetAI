# DataSheetAI

## Overview
DataSheetAI is a modular system that enables users to query CSV data using natural language.  
The system converts user questions into SQL queries using a Large Language Model (LLM), validates the queries, executes them on a local database, and returns the results.

---

## System Architecture

The system is composed of the following modules:

- **CSV Loader (`data_loader.py`)**  
  Loads CSV files and inserts data into the database.  
  (Schema creation and insertion are implemented manually, without using `df.to_sql()`.)

- **Schema Manager (`schema_manager.py`)**  
  Creates and manages database schema and tables.

- **Database Layer (`db.py`)**  
  Handles database connection and query execution.

- **LLM Adapter (`llm_adapter.py`)**  
  Connects to OpenAI API to convert natural language into SQL queries.

- **SQL Validator (`sql_validator.py`)**  
  Ensures generated SQL queries are safe:
  - Only allows `SELECT`
  - Rejects unknown tables
  - Rejects unknown columns

- **Query Service (`query_service.py`)**  
  Orchestrates the pipeline:
  natural language → SQL → validation → execution → result

---

## Features

- Natural language to SQL translation using LLM
- Safe SQL execution with validation
- Modular design with clear separation of concerns
- Supports arbitrary CSV datasets
