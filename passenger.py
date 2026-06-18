import random
from datetime import datetime
import numpy as np
from enum import Enum, auto
import logging
logger = logging.getLogger(__name__)

class PassengerState(Enum):
    AT_HOME = auto()
    WAITING_ELEVATOR = auto()
    IN_ELEVATOR = auto()
    WORKING = auto()

class Passenger:
    def __init__(self, passenger_id: int, total_floors: int):
        self.passenger_id: int = passenger_id
        self.source_floor = 1
        self.destination_floor: int = random.randint(2, total_floors)
        self.arrival_time: datetime = None
        self.set_arrival_time(mean_hour=8, mean_minute=30, std_dev_minutes=15)

        self.state: PassengerState = PassengerState.AT_HOME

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

    def transition_to(self, new_state: PassengerState):
        """
        Cambia el estado del pasajero asegurando que el movimiento sea lógicamente posible.
        """
        # 1. Definimos las reglas del universo para un pasajero
        valid_transitions = {
            PassengerState.AT_HOME: [PassengerState.WAITING_ELEVATOR],
            PassengerState.WAITING_ELEVATOR: [PassengerState.IN_ELEVATOR],
            # Desde el ascensor puede ir a trabajar, o volver a casa (piso 1)
            PassengerState.IN_ELEVATOR: [PassengerState.WORKING, PassengerState.AT_HOME], 
            PassengerState.WORKING: [PassengerState.WAITING_ELEVATOR]
        }

        # 2. Verificamos si el salto es legal
        if new_state not in valid_transitions[self.state]:
            logger.error("ALERTA BUG: Pasajero %s intentó saltar de %s a %s", 
                         self.passenger_id, self.state.name, new_state.name)
            raise RuntimeError(f"Transición ilegal del pasajero {self.passenger_id}: {self.state.name} -> {new_state.name}")

        # 3. Si es legal, registramos el cambio (opcional, muy útil para debug)
        logger.debug("Pasajero %s: %s -> %s", self.passenger_id, self.state.name, new_state.name)
        
        # Efectuamos el cambio
        self.state = new_state