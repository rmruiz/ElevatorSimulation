#from collections import deque
#from typing import Optional

class WaitingQueues:
    def __init__(self, num_elevators: int, total_floors: int):
        self.buttons: dict[tuple[int, int], bool] = {}
        for e in range(num_elevators):
            for f in range(1, total_floors + 1):
                self.buttons[(e, f)] = False # False = Luz apagada

    def press_button(self, elevator_index: int, floor: int) -> None:
        self.buttons[(elevator_index, floor)] = True # Enciende la luz

    def clear_button(self, elevator_index: int, floor: int) -> None:
        self.buttons[(elevator_index, floor)] = False # Apaga la luz

    def is_pressed(self, elevator_index: int, floor: int) -> bool:
        return self.buttons[(elevator_index, floor)]

# class WaitingQueues:
#     def __init__(self, num_elevators: int, total_floors: int):
#         """
#         Initializes the N x M queues using a dictionary with tuple keys.
#         :param num_elevators: Total number of elevators (N)
#         :param total_floors: Maximum number of floors (M). Assumes 1-indexed floors.
#         """
#         self.queues: dict[tuple[int, int], deque[int]] = {}
        
#         # Iteramos usando range para generar los IDs de los pisos
#         for elevator_id in range(num_elevators):
#             for floor_id in range(1, total_floors + 1): # Pisos del 1 al total_floors
#                 self.queues[(elevator_id, floor_id)] = deque()

#     def enqueue_passenger(self, elevator_id: int, floor_id: int, passenger_id: int) -> None:
#         """
#         Adds a passenger_id to the end of the queue for a specific elevator and floor.
#         """
#         self.queues[(elevator_id, floor_id)].append(passenger_id)

#     def dequeue_passenger(self, elevator_id: int, floor_id: int) -> Optional[int]:
#         """
#         Removes and returns the first passenger_id from the queue.
#         Returns None if the queue is empty.
#         """
#         target_queue = self.queues[(elevator_id, floor_id)]
        
#         if target_queue:
#             return target_queue.popleft()
        
#         return None

#     def get_queue_length(self, elevator_id: int, floor_id: int) -> int:
#         """
#         Returns the current number of passengers waiting in a specific queue.
#         """
#         return len(self.queues[(elevator_id, floor_id)])

#     def is_empty(self, elevator_id: int, floor_id: int) -> bool:
#         """
#         Returns True if the specific queue has no passengers.
#         """
#         return len(self.queues[(elevator_id, floor_id)]) == 0