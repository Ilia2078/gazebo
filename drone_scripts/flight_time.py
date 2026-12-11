import time

def flight_time(start):
    return round(time.monotonic() - start, 2)
