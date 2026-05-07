import sqlite3
import hashlib
import os
import threading
from datetime import datetime


class Database:
    def __init__(self, db_name="industry_monitor.db"):
        self.db_name = db_name
        self.conn = sqlite3.connect(self.db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.lock = threading.RLock()
        self.create_tables()
        self.insert_default_machines()

    def create_tables(self):
        # Table utilisateurs
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                first_name TEXT,
                last_name TEXT,
                role TEXT DEFAULT 'operator',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        ''')
        

        # Table machines
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS machines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                machine_type TEXT NOT NULL,
                description TEXT,
                zone TEXT DEFAULT 'Zone-T1',
                status TEXT DEFAULT 'running',
                image_icon TEXT DEFAULT 'robot',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Table paramètres de machine
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS machine_parameters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id INTEGER NOT NULL,
                param_name TEXT NOT NULL,
                param_unit TEXT NOT NULL,
                min_threshold REAL,
                max_threshold REAL,
                current_value REAL DEFAULT 0,
                FOREIGN KEY (machine_id) REFERENCES machines(id)
            )
        ''')

        # Table historique des lectures
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id INTEGER NOT NULL,
                param_name TEXT NOT NULL,
                value REAL NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_alarm INTEGER DEFAULT 0,
                FOREIGN KEY (machine_id) REFERENCES machines(id)
            )
        ''')

        # Table alarmes
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS alarms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id INTEGER NOT NULL,
                param_name TEXT NOT NULL,
                value REAL NOT NULL,
                threshold_type TEXT NOT NULL,
                threshold_value REAL NOT NULL,
                acknowledged INTEGER DEFAULT 0,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (machine_id) REFERENCES machines(id)
            )
        ''')

        # Table historique de télémétrie pour rapports
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id INTEGER NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                temperature REAL,
                vibration REAL,
                pressure REAL,
                rpm REAL,
                load REAL,
                efficiency REAL,
                status TEXT,
                FOREIGN KEY (machine_id) REFERENCES machines(id)
            )
        ''')

        # Table des interventions de maintenance
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS maintenance_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id INTEGER NOT NULL,
                maintenance_type TEXT NOT NULL,
                description TEXT NOT NULL,
                technician TEXT,
                status TEXT NOT NULL DEFAULT 'Scheduled',
                scheduled_date TEXT,
                completed_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (machine_id) REFERENCES machines(id)
            )
        ''')

        self.conn.commit()

    def insert_default_machines(self):
        self.cursor.execute("SELECT COUNT(*) FROM machines")
        if self.cursor.fetchone()[0] > 0:
            return

        machines = [
            ("LP-1", "Labelling & Punching", "Vision system for label placement", "Zone-T2", "running"),
            ("LP-2", "Labelling & Punching", "Automated label applicator", "Zone-T2", "running"),
            ("LP-3", "Labelling & Punching", "High-speed punching unit", "Zone-T2", "running"),
            ("LP-4", "Labelling & Punching", "Dual-head labelling system", "Zone-T2", "running"),
            ("LP-5", "Riveting", "Assembly of metal parts", "Zone-T2", "running"),
            ("LP-6", "Riveting", "Precision riveting station", "Zone-T2", "warning"),
            ("LP-7", "Cutting", "Performs precise cuts on materials", "Zone-T2", "running"),
            ("LP-8", "Cutting", "Laser cutting module", "Zone-T2", "running"),
            ("PK-1", "Packing", "Packs finished products into boxes", "Zone-T1", "running"),
            ("PK-2", "Packing", "Shrink wrap packing station", "Zone-T1", "running"),
            ("WD-1", "Welding", "Robotic arc welding station", "Zone-T1", "running"),
            ("WD-2", "Welding", "Spot welding unit", "Zone-T1", "warning"),
        ]

        for m in machines:
            self.cursor.execute(
                "INSERT INTO machines (name, machine_type, description, zone, status) VALUES (?,?,?,?,?)", m
            )
            machine_id = self.cursor.lastrowid

            # Paramètres par défaut pour chaque machine
            parameters = [
                ("Température", "°C", 10, 85, 45),
                ("Pression", "bar", 0.5, 8.0, 4.2),
                ("Vibration", "mm/s", 0, 12.0, 3.5),
                ("Vitesse Rotation", "RPM", 500, 3500, 1800),
                ("Courant Moteur", "A", 0, 25, 12),
                ("Humidité", "%", 20, 80, 45),
                ("Débit Huile", "L/min", 0.5, 10, 5),
                ("Niveau Bruit", "dB", 30, 95, 65),
            ]

            for p in parameters:
                self.cursor.execute(
                    """INSERT INTO machine_parameters 
                    (machine_id, param_name, param_unit, min_threshold, max_threshold, current_value) 
                    VALUES (?,?,?,?,?,?)""",
                    (machine_id, p[0], p[1], p[2], p[3], p[4])
                )

        self.conn.commit()

    def hash_password(self, password, salt=None):
        if salt is None:
            salt = os.urandom(32).hex()
        pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000).hex()
        return pwd_hash, salt

    def register_user(self, username, email, password, first_name="", last_name="", role="operator"):
        try:
            pwd_hash, salt = self.hash_password(password)
            self.cursor.execute(
                """INSERT INTO users (username, email, password_hash, salt, first_name, last_name, role) 
                VALUES (?,?,?,?,?,?,?)""",
                (username, email, pwd_hash, salt, first_name, last_name, role)
            )
            self.conn.commit()
            return True, "Registration successful!"
        except sqlite3.IntegrityError as e:
            if "username" in str(e):
                return False, "Username already exists!"
            elif "email" in str(e):
                return False, "Email already registered!"
            return False, f"Registration error: {e}"

    def login_user(self, username, password):
        self.cursor.execute("SELECT id, password_hash, salt, first_name, last_name, role FROM users WHERE username=?",
                            (username,))
        result = self.cursor.fetchone()
        if result is None:
            return False, None, "User not found!"

        user_id, stored_hash, salt, first_name, last_name, role = result
        pwd_hash, _ = self.hash_password(password, salt)

        if pwd_hash == stored_hash:
            self.cursor.execute("UPDATE users SET last_login=? WHERE id=?", (datetime.now(), user_id))
            self.conn.commit()
            user_info = {
                "id": user_id,
                "username": username,
                "first_name": first_name,
                "last_name": last_name,
                "role": role
            }
            return True, user_info, "Login successful!"
        return False, None, "Incorrect password!"

    def get_all_machines(self, zone=None):
        with self.lock:
            if zone and zone != "All Zones":
                self.cursor.execute("SELECT * FROM machines WHERE zone=?", (zone,))
            else:
                self.cursor.execute("SELECT * FROM machines")
            columns = [desc[0] for desc in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]

    def get_machine_parameters(self, machine_id):
        with self.lock:
            self.cursor.execute("SELECT * FROM machine_parameters WHERE machine_id=?", (machine_id,))
            columns = [desc[0] for desc in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]

    def update_parameter_value(self, param_id, value):
        with self.lock:
            self.cursor.execute("UPDATE machine_parameters SET current_value=? WHERE id=?", (value, param_id))
            self.conn.commit()

    def update_parameter_thresholds(self, param_id, min_val, max_val):
        self.cursor.execute("UPDATE machine_parameters SET min_threshold=?, max_threshold=? WHERE id=?",
                            (min_val, max_val, param_id))
        self.conn.commit()

    def add_alarm(self, machine_id, param_name, value, threshold_type, threshold_value):
        self.cursor.execute(
            """INSERT INTO alarms (machine_id, param_name, value, threshold_type, threshold_value) 
            VALUES (?,?,?,?,?)""",
            (machine_id, param_name, value, threshold_type, threshold_value)
        )
        self.conn.commit()

    def get_active_alarms(self):
        with self.lock:
            self.cursor.execute("""
                SELECT a.*, m.name as machine_name FROM alarms a 
                JOIN machines m ON a.machine_id = m.id 
                WHERE a.acknowledged = 0 
                ORDER BY a.timestamp DESC
            """)
            columns = [desc[0] for desc in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]

    def acknowledge_alarm(self, alarm_id):
        self.cursor.execute("UPDATE alarms SET acknowledged=1 WHERE id=?", (alarm_id,))
        self.conn.commit()

    def insert_telemetry(self, machine_id, data):
        with self.lock:
            self.cursor.execute(
                """INSERT INTO telemetry (
                    machine_id, temperature, vibration, pressure,
                    rpm, load, efficiency, status
                ) VALUES (?,?,?,?,?,?,?,?)""",
                (
                    machine_id,
                    data.get("temperature"),
                    data.get("vibration"),
                    data.get("pressure"),
                    data.get("rpm"),
                    data.get("load"),
                    data.get("efficiency"),
                    data.get("status"),
                )
            )
            self.conn.commit()

    def get_telemetry(self, machine_id, limit=100):
        with self.lock:
            self.cursor.execute(
                """SELECT timestamp, temperature, vibration, pressure,
                          rpm, load, efficiency, status
                   FROM telemetry
                   WHERE machine_id=?
                   ORDER BY id DESC
                   LIMIT ?""",
                (machine_id, limit)
            )
            columns = [desc[0] for desc in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]

    def get_telemetry_report(self, machine_id=None, limit=500):
        with self.lock:
            if machine_id:
                self.cursor.execute(
                    """SELECT t.timestamp, t.machine_id, m.name AS machine_name,
                              t.temperature, t.vibration, t.pressure, t.rpm,
                              t.load, t.efficiency, t.status
                       FROM telemetry t
                       LEFT JOIN machines m ON m.id = t.machine_id
                       WHERE t.machine_id=?
                       ORDER BY t.id DESC
                       LIMIT ?""",
                    (machine_id, limit)
                )
            else:
                self.cursor.execute(
                    """SELECT t.timestamp, t.machine_id, m.name AS machine_name,
                              t.temperature, t.vibration, t.pressure, t.rpm,
                              t.load, t.efficiency, t.status
                       FROM telemetry t
                       LEFT JOIN machines m ON m.id = t.machine_id
                       ORDER BY t.id DESC
                       LIMIT ?""",
                    (limit,)
                )
            columns = [desc[0] for desc in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]

    def add_maintenance_record(
        self,
        machine_id,
        maintenance_type,
        description,
        technician="",
        status="Scheduled",
        scheduled_date=None,
        completed_date=None,
    ):
        with self.lock:
            self.cursor.execute(
                """INSERT INTO maintenance_records (
                    machine_id, maintenance_type, description, technician,
                    status, scheduled_date, completed_date
                ) VALUES (?,?,?,?,?,?,?)""",
                (
                    machine_id,
                    maintenance_type,
                    description,
                    technician,
                    status,
                    scheduled_date,
                    completed_date,
                )
            )
            self.conn.commit()

    def get_maintenance_records(self, machine_id=None, limit=500):
        with self.lock:
            if machine_id:
                self.cursor.execute(
                    """SELECT mr.id, mr.machine_id, m.name AS machine_name,
                              mr.maintenance_type, mr.description, mr.technician,
                              mr.status, mr.scheduled_date, mr.completed_date,
                              mr.created_at
                       FROM maintenance_records mr
                       LEFT JOIN machines m ON m.id = mr.machine_id
                       WHERE mr.machine_id=?
                       ORDER BY mr.id DESC
                       LIMIT ?""",
                    (machine_id, limit)
                )
            else:
                self.cursor.execute(
                    """SELECT mr.id, mr.machine_id, m.name AS machine_name,
                              mr.maintenance_type, mr.description, mr.technician,
                              mr.status, mr.scheduled_date, mr.completed_date,
                              mr.created_at
                       FROM maintenance_records mr
                       LEFT JOIN machines m ON m.id = mr.machine_id
                       ORDER BY mr.id DESC
                       LIMIT ?""",
                    (limit,)
                )
            columns = [desc[0] for desc in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]

    def update_maintenance_status(self, record_id, status, completed_date=None):
        with self.lock:
            self.cursor.execute(
                "UPDATE maintenance_records SET status=?, completed_date=? WHERE id=?",
                (status, completed_date, record_id)
            )
            self.conn.commit()

    def get_zones(self):
        with self.lock:
            self.cursor.execute("SELECT DISTINCT zone FROM machines")
            return [row[0] for row in self.cursor.fetchall()]

    def add_reading(self, machine_id, param_name, value, is_alarm=0):
        self.cursor.execute(
            "INSERT INTO readings (machine_id, param_name, value, is_alarm) VALUES (?,?,?,?)",
            (machine_id, param_name, value, is_alarm)
        )
        self.conn.commit()

    def update_machine_status(self, machine_id, status):
        self.cursor.execute("UPDATE machines SET status=? WHERE id=?", (status, machine_id))
        self.conn.commit()

    def update_machine_name(self, machine_id, name):
        self.cursor.execute("UPDATE machines SET name=? WHERE id=?", (name, machine_id))
        self.conn.commit()

    def close(self):
        self.conn.close()
