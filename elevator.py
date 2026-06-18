from enum import Enum, auto
import random
import logging

logger = logging.getLogger(__name__)

class Direction(Enum):
    UP = auto()
    IDLE = auto()
    DOWN = auto()

class ElevatorState(Enum):
    IDLE = auto()          # Detenido, sin paradas pendientes, esperando
    MOVING = auto()        # En tránsito entre pisos
    DOORS_OPENING = auto() # Proceso de abrir puertas
    DOORS_OPEN = auto()    # Puertas abiertas (proceso de subir/bajar gente)
    DOORS_CLOSING = auto() # Proceso de cerrar puertas

class Elevator:
    def __init__(self, elevator_id: str, total_floors: int, capacity: int):
        self.elevator_id: str = elevator_id
        self.current_floor = random.randint(2, total_floors)
        self.direction: Direction = Direction.IDLE
        self.floor_stops: set = set()
        self.passengers_inside_set: set = set()
        self.max_capacity = capacity

        self.state: ElevatorState = ElevatorState.IDLE

    @staticmethod
    def id_to_index(elevator_id: str):
        return ord(elevator_id) - ord('A')
    
    @property
    def current_capacity(self):
        return self.max_capacity - len(self.passengers_inside_set)
    
    @property
    def passengers_inside(self):
        return len(self.passengers_inside_set)
    
    def is_idle(self) -> bool:
        return self.direction == Direction.IDLE
    
    def go_down(self):
        self.direction = Direction.DOWN

    def go_up(self):
        self.direction = Direction.UP

    def stop(self):
        self.direction = Direction.IDLE

    def add_stop(self, new_stop: int):
        self.floor_stops.add(new_stop)

    def should_stop_here(self) -> bool:
        return self.current_floor in self.floor_stops
    
    def service_current_floor(self):
        self.floor_stops.discard(self.current_floor)

    def has_no_pending_floors(self) -> bool:
        return not self.floor_stops
    
    def arrive_to_floor(self, floor: int):
        self.current_floor = floor

    def passenger_goes_in(self, passenger_id: int):
        self.passengers_inside_set.add(passenger_id)
    
    def passenger_goes_out(self, passenger_id: int):
        self.passengers_inside_set.discard(passenger_id)

    def transition_to(self, new_state: ElevatorState):
        valid_transitions = {
            # De detenido puede empezar a moverse, o abrir puertas si lo llaman en su mismo piso
            ElevatorState.IDLE: [ElevatorState.MOVING, ElevatorState.DOORS_OPENING],
            
            # Si se mueve, su única salida lógica es empezar a abrir puertas al llegar, o quedar IDLE si por error se cancela todo
            ElevatorState.MOVING: [ElevatorState.DOORS_OPENING, ElevatorState.IDLE],
            
            # Si empieza a abrir, debe terminar de abrir
            ElevatorState.DOORS_OPENING: [ElevatorState.DOORS_OPEN],
            
            # Con puertas abiertas, el siguiente paso es empezar a cerrarlas
            ElevatorState.DOORS_OPEN: [ElevatorState.DOORS_CLOSING],
            
            # ¡AQUÍ ESTÁ LA MAGIA! Mientras cierra, puede: 
            # 1. Terminar y moverse. 2. Quedarse IDLE. 3. ¡Reabrir porque alguien metió la mano! (Llamada tardía)
            ElevatorState.DOORS_CLOSING: [ElevatorState.MOVING, ElevatorState.IDLE, ElevatorState.DOORS_OPENING]
        }

        if new_state not in valid_transitions[self.state]:
            logger.error("ALERTA BUG FÍSICO: Ascensor %s intentó saltar de %s a %s", 
                         self.elevator_id, self.state.name, new_state.name)
            raise RuntimeError(f"Transición ilegal del ascensor {self.elevator_id}: {self.state.name} -> {new_state.name}")

        logger.debug("Ascensor %s: %s -> %s", self.elevator_id, self.state.name, new_state.name)
        self.state = new_state

