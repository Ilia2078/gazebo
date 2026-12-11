import json
import time

start = time.monotonic()

# Здесь код взлёта, полёта и посадки
input("Нажми Enter после посадки: ")

report = {
    "objects_count": 0,
    "objects": [],
    "flight_time_s": round(time.monotonic() - start, 2)
}

with open("report.json", "w") as f:
    json.dump(report, f, indent=4)

print(json.dumps(report, indent=4))
