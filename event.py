from enum import IntEnum
from datetime import datetime

class EventType(IntEnum):
    ARRIVAL = 0
    ELEVATOR_CALL = 1
    ELEVATOR_IN_FLOOR = 2
    ELEVATOR_OPENS_DOOR = 3
    ELEVATOR_LET_PEOPLE_GET_DOWN = 4
    PERSON_GOES_TO_WORK = 5
    ELEVATOR_LET_PEOPLE_GET_UP = 6
    ELEVATOR_CLOSES_DOOR = 7
    PERSON_GOES_HOME= 8
    PERSON_FINISHES_WORK = 9

class Event:
    def __init__(self, timestamp: datetime, event_type: EventType, description: str, passenger_id: int=0, elevator_id: str="", floor: int=0):
        self.timestamp: datetime = timestamp
        self.event_type: EventType = event_type
        self.description: str = description
        self.passenger_id: int = passenger_id
        self.elevator_id: str = elevator_id
        self.floor: int = floor

    def __lt__(self, other):
        if not isinstance(other, Event):
            return NotImplemented
        return self.timestamp < other.timestamp
