class WaitingQueues:
    def __init__(self, num_elevators: int, total_floors: int):
        self.buttons: dict[tuple[int, int], bool] = {}
        for e in range(num_elevators):
            for f in range(1, total_floors + 1):
                self.buttons[(e, f)] = False

    def press_button(self, elevator_index: int, floor: int) -> None:
        self.buttons[(elevator_index, floor)] = True

    def clear_button(self, elevator_index: int, floor: int) -> None:
        self.buttons[(elevator_index, floor)] = False 

    def is_pressed(self, elevator_index: int, floor: int) -> bool:
        return self.buttons[(elevator_index, floor)]
