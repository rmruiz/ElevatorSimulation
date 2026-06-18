import logging
from typing import List, Optional

from elevator import Direction, Elevator

logger = logging.getLogger(__name__)

class ElevatorSelectionScores:
    """Constantes para el algoritmo de selección."""
    SAME_DIRECTION_BONUS = 1000
    IDLE_BONUS = 500
    WRONG_DIRECTION_PENALTY = -1000
    DISTANCE_FACTOR = 1000

class ElevatorController:
    """Gestiona la lógica de negocio de la flota de ascensores."""

    def __init__(self, num_elevators: int, total_floors: int, capacity: int):
        self.elevators: List[Elevator] = []
        for index in range(num_elevators):
            elevator_id = chr(ord('A') + index)
            elevator = Elevator(elevator_id, total_floors, capacity)
            logger.info(
                "Controlador: Se agrega Ascensor %s, ubicado en piso %s",
                elevator_id,
                elevator.current_floor,
            )
            self.elevators.append(elevator)

    def get_elevator(self, elevator_id: str) -> Elevator:
        """Devuelve la instancia del ascensor basándose en su ID (A, B, C...)."""
        return self.elevators[Elevator.id_to_index(elevator_id)]

    def is_completely_idle(self, elevator_id: str) -> bool:
        """Verifica si un ascensor está totalmente libre de tareas."""
        elevator = self.get_elevator(elevator_id)
        return elevator.is_idle() and elevator.has_no_pending_floors()

    def select_nearest_elevator(self, target_floor: int) -> Optional[str]:
        """Selecciona el ascensor más óptimo para una llamada."""
        if not self.elevators:
            return None

        best_elevator = max(
            self.elevators,
            key=lambda elevator: self._elevator_score(elevator, target_floor),
            default=None,
        )
        return best_elevator.elevator_id if best_elevator else None

    def _elevator_score(self, elevator: Elevator, target_floor: int) -> int:
        score = 0
        if elevator.direction == Direction.UP and elevator.current_floor <= target_floor:
            score += ElevatorSelectionScores.SAME_DIRECTION_BONUS
        elif elevator.direction == Direction.DOWN and elevator.current_floor >= target_floor:
            score += ElevatorSelectionScores.SAME_DIRECTION_BONUS
        elif elevator.direction == Direction.IDLE:
            score += ElevatorSelectionScores.IDLE_BONUS
        else:
            score += ElevatorSelectionScores.WRONG_DIRECTION_PENALTY

        score += ElevatorSelectionScores.DISTANCE_FACTOR - abs(elevator.current_floor - target_floor)
        return score

    def decide_next_move(self, elevator_id: str) -> Optional[int]:
        """Analiza las paradas pendientes y decide el siguiente piso."""
        elevator = self.get_elevator(elevator_id)

        if elevator.has_no_pending_floors():
            elevator.stop()
            return None

        self._update_direction(elevator)
        if elevator.direction == Direction.IDLE:
            return None

        return (
            elevator.current_floor + 1
            if elevator.direction == Direction.UP
            else elevator.current_floor - 1
        )

    def _update_direction(self, elevator: Elevator) -> None:
        if elevator.direction == Direction.IDLE:
            next_stop = min(elevator.floor_stops, key=lambda floor: abs(floor - elevator.current_floor))
            if next_stop > elevator.current_floor:
                elevator.go_up()
            elif next_stop < elevator.current_floor:
                elevator.go_down()
            else:
                elevator.stop()
            return

        if elevator.direction == Direction.UP and not any(
            stop > elevator.current_floor for stop in elevator.floor_stops
        ):
            elevator.go_down()
        elif elevator.direction == Direction.DOWN and not any(
            stop < elevator.current_floor for stop in elevator.floor_stops
        ):
            elevator.go_up()
        return
