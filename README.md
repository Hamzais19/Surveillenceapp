# Industry 4.0 Real-Time Monitoring System

A desktop monitoring application built with Python, PyQt5, and SQLite. The app provides user login/registration, secure local account storage, and a live dashboard for simulated industrial machine parameters.

## Features

- Login page with admin access
- Register page for new users
- SQLite database for saved users
- SQLite telemetry history for machine readings
- Salted password hashing with PBKDF2
- Real-time machine monitoring dashboard
- Live simulated telemetry updates
- Machine status indicators: Running, Warning, Critical
- Machine detail dialog
- Parameter overview table
- Reports page with CSV and PDF export
- Maintenance records page and machine maintenance tab
- Dark industrial UI theme

## Default Admin Account

```text
Username: admin
Password: admin
```

## Requirements

- Python 3.10 or newer
- PyQt5

Install PyQt5 if needed:

```bash
pip install PyQt5
```

## Run The App

From the project folder:

```bash
python main.py
```

## Register A New User

1. Run the app.
2. Click `Register`.
3. Enter name, username, password, and password confirmation.
4. Click `Create Account`.
5. Log in with the new username and password.

User accounts are saved in:

```text
surveillance.db
```

Passwords are not stored as plain text. The app stores salted password hashes.

## Project Files

```text
main.py              Application entry point
database.py          SQLite users database and machine metadata
login_window.py      Login and registration UI
main_dashboard.py    Main monitoring dashboard
machine_detail.py    Machine detail dialog
simulator.py         Live simulated machine telemetry
styles.py            Dark theme stylesheet
surveillance.db      SQLite database file created by the app
```

## Notes

- The machine telemetry is simulated for demonstration.
- User accounts are persistent because they are saved in SQLite.
- Machine telemetry snapshots are saved in SQLite each time the simulator updates.
- Reports can be exported from the dashboard sidebar using the Reports page.
- Maintenance records are saved in SQLite and can be added from the Maintenance page or a machine detail view.
# Surveillenceapp
