import random
from datetime import datetime
import numpy as np

class Passenger:
    def __init__(self, passenger_id: int, total_floors: int):
        self.id: int = passenger_id
        self.source_floor = 1
        self.destination_floor: int = random.randint(2, total_floors)
        self.set_arrival_time()

    def set_arrival_time(self, mean_hour=9, mean_minute=0, std_dev_minutes=10):
        mean_minutes = mean_hour * 60 + mean_minute
        random_minutes = np.random.normal(mean_minutes, std_dev_minutes)
        min_hour = ( mean_hour - 1 ) * 60
        max_hour = ( mean_hour + 1 ) * 60
        clamped_minutes = np.clip(random_minutes, min_hour, max_hour)
        hours = int(clamped_minutes // 60)
        minutes = int(clamped_minutes % 60)
        seconds = int((random_minutes - int(random_minutes)) * 60) % 60

        self.arrival_time = datetime(2026, 1, 1, hours, minutes, seconds)
