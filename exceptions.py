class ElevatorOutOfBoundsError(Exception):
    """Lanzada cuando un ascensor intenta cruzar los topes del edificio."""
    pass

class HandlerNotDefinedError(Exception):
    """Lanzada cuando se recibe un handler no desarrollado."""
    pass