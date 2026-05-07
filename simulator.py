import random
import math
import time
from PyQt5.QtCore import QThread, pyqtSignal


class DataSimulator(QThread):
    """Simule les données en temps réel des capteurs"""
    data_updated = pyqtSignal(dict)  # Signal émis avec les nouvelles données

    def __init__(self, db, update_interval=1000):
        super().__init__()
        self.db = db
        self.update_interval = update_interval  # millisecondes
        self.running = True
        self.time_counter = 0
        self.machine_base_values = {}

    def initialize_base_values(self):
        machines = self.db.get_all_machines()
        for machine in machines:
            params = self.db.get_machine_parameters(machine['id'])
            self.machine_base_values[machine['id']] = {}
            for param in params:
                self.machine_base_values[machine['id']][param['id']] = {
                    'base': param['current_value'],
                    'min_t': param['min_threshold'],
                    'max_t': param['max_threshold'],
                    'name': param['param_name'],
                    'phase': random.uniform(0, 2 * math.pi)
                }

    def run(self):
        self.initialize_base_values()

        while self.running:
            self.time_counter += 1
            all_updates = {}

            for machine_id, params in self.machine_base_values.items():
                machine_updates = {}
                has_alarm = False

                for param_id, param_info in params.items():
                    base = param_info['base']
                    min_t = param_info['min_t']
                    max_t = param_info['max_t']
                    phase = param_info['phase']

                    # Simulation réaliste avec bruit + oscillation sinusoïdale
                    range_val = max_t - min_t
                    noise = random.gauss(0, range_val * 0.02)
                    oscillation = math.sin(self.time_counter * 0.05 + phase) * range_val * 0.08
                    drift = math.sin(self.time_counter * 0.005 + phase * 2) * range_val * 0.05

                    # Occasionnellement simuler un pic (1% de chance)
                    spike = 0
                    if random.random() < 0.01:
                        spike = random.choice([-1, 1]) * range_val * 0.3

                    new_value = base + noise + oscillation + drift + spike
                    new_value = max(min_t * 0.5, min(max_t * 1.3, new_value))
                    new_value = round(new_value, 2)

                    # Vérifier les seuils
                    is_alarm = new_value > max_t or new_value < min_t
                    if is_alarm:
                        has_alarm = True

                    machine_updates[param_id] = {
                        'value': new_value,
                        'is_alarm': is_alarm,
                        'name': param_info['name'],
                        'min_threshold': min_t,
                        'max_threshold': max_t
                    }

                    # Mettre à jour la valeur dans la base
                    try:
                        self.db.update_parameter_value(param_id, new_value)
                    except Exception:
                        pass

                all_updates[machine_id] = {
                    'parameters': machine_updates,
                    'has_alarm': has_alarm
                }
                try:
                    self.db.insert_telemetry(
                        machine_id,
                        self._telemetry_from_parameters(machine_updates, has_alarm)
                    )
                except Exception:
                    pass

            self.data_updated.emit(all_updates)
            self.msleep(self.update_interval)

    def stop(self):
        self.running = False
        if self.isRunning() and not self.wait(3000):
            self.terminate()
            self.wait()

    def _telemetry_from_parameters(self, machine_updates, has_alarm):
        telemetry = {"status": "Warning" if has_alarm else "Running"}

        for param_data in machine_updates.values():
            name = param_data["name"].lower()
            value = param_data["value"]

            if "temp" in name:
                telemetry["temperature"] = value
            elif "vib" in name:
                telemetry["vibration"] = value
            elif "pressure" in name:
                telemetry["pressure"] = value
            elif "rpm" in name or "speed" in name:
                telemetry["rpm"] = value
            elif "load" in name:
                telemetry["load"] = value
            elif "eff" in name:
                telemetry["efficiency"] = value

        return telemetry
