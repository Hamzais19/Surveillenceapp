# Project Documentation

## Project Name

Industry 4.0 Real-Time Monitoring System

## Description

This project is a Python desktop application for monitoring industrial machines in real time. It uses PyQt5 for the graphical interface, SQLite for user account storage, and a simulator module to generate live machine parameters such as temperature, vibration, pressure, RPM, load, efficiency, and status.

The system supports both admin login and new user registration. Registered users are saved in a local SQLite database.

## Technology Stack

```text
Language: Python
GUI Framework: PyQt5
Database: SQLite
Database File: surveillance.db
Authentication: Username/password with salted password hashing
```

## Main Features

- User authentication
- New user registration
- Persistent SQLite user database
- Persistent SQLite telemetry history
- Secure password hashing
- Real-time monitoring dashboard
- Simulated live machine parameters
- Machine cards with status colors
- Machine parameter table
- Machine detail popup window
- Reports page with CSV and PDF export
- Maintenance records page and machine maintenance tab
- Dark theme interface
- Logout and return to login screen

## Project Structure

```text
surveillence/
|-- main.py
|-- database.py
|-- login_window.py
|-- main_dashboard.py
|-- machine_detail.py
|-- simulator.py
|-- styles.py
|-- surveillance.db
|-- README.md
|-- PROJECT.md
```

Generated files such as `__pycache__` are not part of the source code.

## File Responsibilities

### main.py

The application entry point.

Responsibilities:

- Creates the `QApplication`
- Applies the dark theme
- Creates the shared `Database` object
- Shows the login window
- Opens the dashboard after successful login
- Handles logout by returning to the login screen

### database.py

Handles application data.

Responsibilities:

- Creates and connects to `surveillance.db`
- Creates the `users` table if it does not exist
- Creates the `telemetry` table if it does not exist
- Creates the `maintenance_records` table if it does not exist
- Creates the default admin user
- Registers new users
- Authenticates existing users
- Hashes passwords using PBKDF2
- Saves machine telemetry snapshots
- Fetches recent telemetry history by machine
- Fetches telemetry report rows for CSV and PDF exports
- Saves and fetches machine maintenance records
- Stores machine metadata
- Provides machine lists to the dashboard and simulator

### login_window.py

Contains the login and registration interface.

Responsibilities:

- Shows username and password login inputs
- Emits `login_successful` when authentication succeeds
- Opens the register dialog
- Validates new account form fields
- Saves new users through the database layer
- Displays login and registration messages

### main_dashboard.py

Contains the main monitoring dashboard.

Responsibilities:

- Displays summary counters
- Displays machine monitoring cards
- Displays the parameter overview table
- Receives live telemetry from the simulator
- Updates machine values in real time
- Opens machine detail dialogs
- Shows the Reports page
- Shows the Maintenance page
- Exports telemetry history as CSV
- Exports telemetry history as PDF
- Emits logout signal

### machine_detail.py

Contains the machine detail popup dialog.

Responsibilities:

- Shows detailed values for a selected machine
- Displays temperature, vibration, pressure, RPM, load, efficiency, and last update
- Shows maintenance records for the selected machine
- Adds and completes maintenance records
- Updates when the selected machine receives new live data

### simulator.py

Generates live simulated machine telemetry.

Responsibilities:

- Creates initial telemetry values for each machine
- Updates values on a timer
- Saves each generated telemetry snapshot in SQLite
- Emits updated machine data to the dashboard
- Calculates machine status from parameter thresholds

Status logic:

```text
Running  = values are normal
Warning  = elevated temperature, vibration, pressure gap, or low efficiency
Critical = high temperature, high vibration, or large pressure gap
```

### styles.py

Contains the global dark theme.

Responsibilities:

- Styles windows, labels, inputs, buttons, cards, tables, progress bars, and status labels
- Provides visual colors for Running, Warning, and Critical states

## Database Design

Database file:

```text
surveillance.db
```

Users table:

```sql
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    name TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'operator',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

Telemetry table:

```sql
CREATE TABLE IF NOT EXISTS telemetry (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id TEXT NOT NULL,
    timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    temperature REAL,
    vibration REAL,
    pressure REAL,
    rpm REAL,
    load REAL,
    efficiency REAL,
    status TEXT
);
```

Maintenance records table:

```sql
CREATE TABLE IF NOT EXISTS maintenance_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id TEXT NOT NULL,
    maintenance_type TEXT NOT NULL,
    description TEXT NOT NULL,
    technician TEXT,
    status TEXT NOT NULL DEFAULT 'Scheduled',
    scheduled_date TEXT,
    completed_date TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(machine_id) REFERENCES machines(id)
);
```

## Authentication Flow

1. User enters username and password.
2. `LoginWindow` sends credentials to `Database.authenticate_user`.
3. Database loads the user record from SQLite.
4. The entered password is hashed with the saved salt.
5. The generated hash is compared with the stored hash.
6. If it matches, the dashboard opens.
7. If it fails, an error message is shown.

## Registration Flow

1. User clicks `Register`.
2. The register dialog opens.
3. User enters name, username, password, and confirmation.
4. The app checks that passwords match.
5. The database checks that the username is unique.
6. Password is hashed with a new random salt.
7. New user is inserted into SQLite.
8. User can log in with the new account.

## Telemetry Storage Flow

1. `MachineSimulator` generates live values for every machine.
2. Each machine record is passed to `Database.insert_telemetry`.
3. SQLite stores the snapshot in the `telemetry` table.
4. `Database.get_telemetry(machine_id, limit)` can fetch the latest rows for a machine.
5. Rows are returned newest first.

## Report Export Flow

1. User opens the `Reports` page from the dashboard sidebar.
2. User selects all machines or one machine.
3. The dashboard loads saved telemetry rows from `Database.get_telemetry_report`.
4. `Export CSV` writes the table to a `.csv` file.
5. `Export PDF` renders the same report to a `.pdf` file using Qt's PDF printer.

## Maintenance Record Flow

1. User opens the `Maintenance` page from the dashboard sidebar or opens a machine detail view.
2. User clicks `Add Record`.
3. User enters maintenance type, technician, status, scheduled date, and description.
4. The record is saved to SQLite through `Database.add_maintenance_record`.
5. Records can be reviewed by machine or across all machines.
6. Open records can be marked as completed.

## Machine List

The project currently monitors six simulated machines:

```text
CNC-01  CNC Milling Center   Line A     Milling
RBT-02  Assembly Robot       Line A     Robotics
PRS-03  Hydraulic Press      Line B     Press
PKG-04  Packaging Unit       Line C     Packaging
CMP-05  Air Compressor       Utilities  Compressor
CNV-06  Main Conveyor        Line C     Conveyor
```

## Monitored Parameters

Each machine displays:

```text
Temperature
Vibration
Pressure
RPM
Load
Efficiency
Status
Last update time
```

## How To Run

```bash
python main.py
```

## Default Login

```text
Username: admin
Password: admin
```

## Future Improvements

- Add real sensor integration
- Add charts for parameter trends
- Add alerts and notifications
- Add admin user management
- Add role-based permissions
