import logging
from typing import List, Optional
from elevator import Elevator, Direction

logger = logging.getLogger(__name__)

class ElevatorController:
    """
    Gestiona la lógica de negocio de la flota de ascensores: 
    creación, asignación de llamadas, cálculo de rutas y control de dirección.
    """
    def __init__(self, num_elevators: int, total_floors: int, capacity: int):
        self.elevators: List[Elevator] = []
        for i in range(num_elevators):
            elevator_id = chr(ord('A') + i)
            new_elevator = Elevator(elevator_id, total_floors, capacity)
            logger.info("Controlador: Se agrega Ascensor %s, ubicado en piso %s", elevator_id, new_elevator.current_floor)
            self.elevators.append(new_elevator)

    def get_elevator(self, elevator_id: str) -> Elevator:
        """Devuelve la instancia del ascensor basándose en su ID (A, B, C...)."""
        return self.elevators[Elevator.id_to_index(elevator_id)]

    def is_completely_idle(self, elevator_id: str) -> bool:
        """Verifica si un ascensor está totalmente libre de tareas."""
        elevator = self.get_elevator(elevator_id)
        return elevator.is_idle() and elevator.has_no_pending_floors()

    def select_nearest_elevator(self, target_floor: int) -> Optional[str]:
        """
        Algoritmo de asignación: Selecciona el ascensor más óptimo para una llamada
        basado en distancia y dirección actual de viaje.
        """
        if not self.elevators:
            return None
            
        best_elevator = None
        best_score = float('-inf')  
        
        for elevator in self.elevators:
            distance = abs(elevator.current_floor - target_floor)
            score = 0
            
            if elevator.direction == Direction.UP and elevator.current_floor <= target_floor:
                score += 1000
            elif elevator.direction == Direction.DOWN and elevator.current_floor >= target_floor:
                score += 1000
            elif elevator.direction == Direction.IDLE:
                score += 500
            else:
                score -= 1000
            
            score += (1000 - distance)
            
            if score > best_score:
                best_score = score
                best_elevator = elevator
        
        return best_elevator.id if best_elevator else None

    def decide_next_move(self, elevator_id: str) -> Optional[int]:
        """
        Analiza las paradas del ascensor y decide hacia qué piso debe dirigirse a continuación.
        Ajusta la dirección (UP/DOWN/IDLE) internamente.
        Retorna el número del siguiente piso, o None si debe detenerse.
        """
        elevator = self.get_elevator(elevator_id)

        if elevator.has_no_pending_floors():
            elevator.stop()
            return None

        # Lógica de enrutamiento (barrido)
        if elevator.direction == Direction.IDLE:
            target = list(elevator.floor_stops)[0] 
            if target > elevator.current_floor: 
                elevator.go_up()
            else: 
                elevator.go_down()
        else:
            if elevator.direction == Direction.UP and not any(f > elevator.current_floor for f in elevator.floor_stops):
                elevator.go_down() 
            elif elevator.direction == Direction.DOWN and not any(f < elevator.current_floor for f in elevator.floor_stops):
                elevator.go_up() 

        # Calculamos el piso físicamente contiguo según la dirección que tomó
        next_floor = elevator.current_floor + 1 if elevator.direction == Direction.UP else elevator.current_floor - 1
        return next_floor