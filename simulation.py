from datetime import datetime, timedelta
from typing import List
from queue import PriorityQueue
import logging

# Configuración básica del logger
logging.basicConfig(level=logging.WARNING, format='%(message)s')
logger = logging.getLogger(__name__)

from passenger import Passenger
from elevator import Elevator, Direction
from event import Event, EventType
from waitingqueue import WaitingQueues
from exceptions import ElevatorOutOfBoundsError, HandlerNotDefinedError
from controller import ElevatorController  # <-- Importamos el Cerebro

TOTAL_ELEVATORS = 4
TOTAL_FLOORS = 12
TOTAL_PASSENGERS = 700
SECONDS_PER_FLOOR = 2
SECONDS_TO_OPEN_DOOR = 2
SECONDS_TO_CLOSE_DOOR = 4
SECONDS_TO_GET_DOWN = 0.2
ELEVATOR_MAX_CAPACITY = 15

class Simulation:
    def __init__(self):
        self.current_time: datetime = datetime.now()
        self.passengers: List[Passenger] = []
        self.events_queue: PriorityQueue[Event] = PriorityQueue()
        self.waiting_passengers: WaitingQueues = WaitingQueues(TOTAL_ELEVATORS, TOTAL_FLOORS)
        self.trip_start_times: dict[int, datetime] = {} 
        self.trip_durations: List[float] = []
        
        # --- NUESTRO CONTROLADOR (El Cerebro) ---
        self.controller: ElevatorController = None

    def setup(self, total_elevators: int, total_floors: int, total_passengers: int):
        # Inicializamos el controlador pasándole los parámetros físicos
        self.controller = ElevatorController(total_elevators, total_floors, ELEVATOR_MAX_CAPACITY)
        
        for passenger_id in range(total_passengers):
            new_passenger = Passenger(passenger_id, total_floors)
            self.passengers.append(new_passenger)

            arrival_time = new_passenger.arrival_time
            event_description = f"Llega persona id:{passenger_id}, va al piso: {new_passenger.destination_floor}"
            
            new_event = Event(arrival_time, EventType.ARRIVAL, event_description , passenger_id)
            self.events_queue.put((arrival_time, new_event))
            
        # Configurar tiempo inicial
        self.current_time = datetime.strptime("00:00", "%H:%M") 

    def process_event(self, event: Event):
        logger.info("EVENTO: %s - %s", event.timestamp.strftime('%H:%M:%S'), event.description)
        handlers = {
            EventType.ARRIVAL: self.processes_arrival,
            EventType.ELEVATOR_CALL: self.processes_elevator_call,
            EventType.ELEVATOR_IN_FLOOR: self.processes_elevator_in_floor,
            EventType.ELEVATOR_OPENS_DOOR: self.processes_elevator_opens_door,
            EventType.ELEVATOR_LET_PEOPLE_GET_DOWN: self.processes_elevator_let_people_get_down,
            EventType.PERSON_GOES_TO_WORK: self.processes_elevator_person_goes_to_work,
            EventType.ELEVATOR_LET_PEOPLE_GET_UP: self.processes_elevator_let_people_get_up,
            EventType.ELEVATOR_CLOSES_DOOR: self.processes_elevator_closes_door,
            EventType.PERSON_GOES_HOME: self.processes_person_goes_home,
            EventType.PERSON_FINISHES_WORK: self.processes_elevator_person_finishes_work
        }

        handler = handlers.get(event.event_type)
        if handler is None:
            raise HandlerNotDefinedError(f"Evento no configurado: {event.event_type}")

        handler(event)

    def processes_arrival(self, event: Event):
        self.trip_start_times[event.passenger_id] = event.timestamp
        destination_floor = self.passengers[event.passenger_id].destination_floor
        source_floor = self.passengers[event.passenger_id].source_floor

        # Delegamos la lógica de selección al controlador
        best_elevator_id = self.controller.select_nearest_elevator(source_floor)

        logger.debug("    agregamos a passenger id:%s, a cola [A:%s,P:%s]", event.passenger_id, best_elevator_id, source_floor)
        self.waiting_passengers.enqueue_passenger(Elevator.id_to_index(best_elevator_id), source_floor, event.passenger_id)

        event_description = f"Pasajero id:{event.passenger_id}, llama a ascensor {best_elevator_id} desde piso {source_floor}, va al piso {destination_floor}"
        next_timestamp = event.timestamp + timedelta(seconds=1)
        next_event = Event(next_timestamp, EventType.ELEVATOR_CALL, event_description, event.passenger_id, best_elevator_id, source_floor)
        
        self.events_queue.put((next_timestamp, next_event))

    def processes_elevator_call(self, event: Event):
        cola_vacia = self.waiting_passengers.is_empty(Elevator.id_to_index(event.elevator_id), event.floor)
        if cola_vacia:
            logger.debug("   [IGNORADO] Llamada fantasma. Ya no hay nadie esperando en piso %s", event.floor)
            return

        now = event.timestamp
        
        # Obtenemos el estado directo desde el controlador
        is_completely_idle = self.controller.is_completely_idle(event.elevator_id)
        elevator = self.controller.get_elevator(event.elevator_id)

        elevator.add_stop(event.floor)
        logger.debug("   elev stops:%s", elevator.floor_stops)

        if is_completely_idle:
            logger.debug("   esta detenido hay que hacerlo partir")
            if elevator.current_floor == event.floor:
                logger.debug("   ya estamos en el piso, solo hay que dejar subir a los pasajeros")
                event_description = f"Ascensor {event.elevator_id} abriendo puerta en piso {event.floor}"
                next_timestamp = now + timedelta(seconds=SECONDS_TO_OPEN_DOOR)
                next_event = Event(next_timestamp, EventType.ELEVATOR_OPENS_DOOR, event_description, 0, event.elevator_id, event.floor)
                self.events_queue.put((next_timestamp, next_event)) 
            else:
                # El controlador calcula el movimiento y la dirección
                next_floor = self.controller.decide_next_move(event.elevator_id)
                
                if next_floor is None:
                    return

                if elevator.direction == Direction.UP:
                    logger.debug("   ahora esta en movimiento up")
                else:
                    logger.debug("   ahora esta en movimiento down")
                
                e_id = event.elevator_id
                if next_floor < 1:
                    raise ElevatorOutOfBoundsError("Se nos fue el Ascensor al subsuelo")
                    
                event_description = f"Ascensor {e_id} cambiando a piso {next_floor}"
                next_timestamp = now + timedelta(seconds=SECONDS_PER_FLOOR+1)
                next_event = Event(next_timestamp, EventType.ELEVATOR_IN_FLOOR, event_description, 0, e_id, next_floor)
                self.events_queue.put((next_timestamp, next_event)) 

    def processes_elevator_in_floor(self, event: Event):
        now = event.timestamp
        e_id = event.elevator_id
        elevator = self.controller.get_elevator(event.elevator_id)
        
        elevator.arrive_to_floor(event.floor)
        logger.debug("   pending stops: %s", elevator.floor_stops)
        
        if elevator.should_stop_here():
            logger.debug("   debemos recoger pasajeros")
            logger.debug("   vamos a abrir las puertas")
            event_description = f"Ascensor {e_id} abriendo puerta en piso {event.floor}"
            next_timestamp = now + timedelta(seconds=SECONDS_TO_OPEN_DOOR)
            next_event = Event(next_timestamp, EventType.ELEVATOR_OPENS_DOOR, event_description, 0, e_id, event.floor)
            self.events_queue.put((next_timestamp, next_event)) 
        else:
            logger.debug("   nada que hacer en este piso, seguimos")
            logger.debug("   pending stops: %s", elevator.floor_stops)
            
            # Pedimos al controlador hacia donde avanzar
            next_floor = elevator.current_floor + 1 if elevator.direction == Direction.UP else elevator.current_floor - 1
            logger.debug("   siguiente piso %s", next_floor)
            
            if next_floor < 1:
                raise ElevatorOutOfBoundsError("Se nos fue el Ascensor al -1")
                
            event_description = f"Ascensor {e_id} cambiando a piso {next_floor}"
            next_timestamp = now + timedelta(seconds=SECONDS_PER_FLOOR)
            next_event = Event(next_timestamp, EventType.ELEVATOR_IN_FLOOR, event_description, 0, e_id, next_floor)
            self.events_queue.put((next_timestamp, next_event)) 

    def processes_elevator_opens_door(self, event: Event):
        logger.debug("   abriendo puerta")
        now = event.timestamp
        e_id = event.elevator_id

        elevator = self.controller.get_elevator(e_id)
        elevator.service_current_floor()

        event_description = f"Ascensor {e_id} comieza descarga de pasajeros en piso {event.floor}"
        next_event = Event(now, EventType.ELEVATOR_LET_PEOPLE_GET_DOWN, event_description, 0, e_id, event.floor)
        self.events_queue.put((now, next_event))

    def processes_elevator_let_people_get_down(self, event: Event):
        now = event.timestamp
        e_id = event.elevator_id
        elevator = self.controller.get_elevator(event.elevator_id)
        total_passenger_out = 0
        
        logger.debug("   pasajeros adentro:%s", elevator.passengers_inside)
        for passenger_id in list(elevator.passengers_inside_set):
            if self.passengers[passenger_id].destination_floor == event.floor:
                total_passenger_out += 1
                elevator.passenger_goes_out(passenger_id)
                
                if event.floor == 1:
                    event_description = f"Persona id:{passenger_id} baja del ascensor {e_id} en piso {event.floor} a su casa"
                    next_timestamp = now + timedelta(seconds=SECONDS_TO_GET_DOWN*total_passenger_out)
                    next_event = Event(next_timestamp, EventType.PERSON_GOES_HOME, event_description, passenger_id, e_id, event.floor)
                    self.events_queue.put((next_timestamp, next_event))
                else:
                    event_description = f"Persona id:{passenger_id} baja del ascensor {e_id} en piso {event.floor} para trabajar"
                    next_timestamp = now + timedelta(seconds=SECONDS_TO_GET_DOWN*total_passenger_out)
                    next_event = Event(next_timestamp, EventType.PERSON_GOES_TO_WORK, event_description, passenger_id, e_id, event.floor)
                    self.events_queue.put((next_timestamp, next_event))

        event_description = f"{total_passenger_out} personas bajaron del Ascensor {e_id} en piso {event.floor}"
        next_timestamp = now + timedelta(seconds=SECONDS_TO_GET_DOWN*total_passenger_out)
        next_event = Event(next_timestamp, EventType.ELEVATOR_LET_PEOPLE_GET_UP, event_description, 0, e_id, event.floor)
        self.events_queue.put((next_timestamp, next_event))
        logger.debug("   ahora deberían subir las personas")
    
    def processes_elevator_person_goes_to_work(self, event: Event):
        start_time = self.trip_start_times.pop(event.passenger_id, None)
        if start_time:
            duracion = (event.timestamp - start_time).total_seconds()
            self.trip_durations.append(duracion)
            logger.debug("    [MÉTRICA] Pasajero %s llegó al trabajo. Tiempo total: %ss", event.passenger_id, duracion)
            
        source_floor = self.passengers[event.passenger_id].destination_floor
        destination_floor = self.passengers[event.passenger_id].source_floor
        
        self.passengers[event.passenger_id].destination_floor = destination_floor
        self.passengers[event.passenger_id].source_floor = source_floor
        
        self.passengers[event.passenger_id].set_arrival_time(mean_hour=18, mean_minute=0, std_dev_minutes=10)
        finish_work_time = self.passengers[event.passenger_id].arrival_time
        logger.debug("    se va a trabajar hasta las dt:%s", finish_work_time.strftime('%H:%M:%S'))
        event_description = f"Pasajero id:{event.passenger_id}, termina su trabajo, swap: desde piso {source_floor}, va al piso {destination_floor}"

        next_event = Event(finish_work_time, EventType.PERSON_FINISHES_WORK, event_description, event.passenger_id, "", source_floor)
        self.events_queue.put((finish_work_time, next_event))
        

    def processes_elevator_person_finishes_work(self, event: Event):
        self.trip_start_times[event.passenger_id] = event.timestamp
        destination_floor = self.passengers[event.passenger_id].destination_floor
        source_floor = self.passengers[event.passenger_id].source_floor
        
        # Delegamos la asignación al controlador
        best_elevator_id = self.controller.select_nearest_elevator(source_floor)
        event_description = f"Pasajero id:{event.passenger_id}, llama a ascensor {best_elevator_id} desde piso {source_floor}, va al piso {destination_floor}"
        
        self.waiting_passengers.enqueue_passenger(Elevator.id_to_index(best_elevator_id), source_floor,event.passenger_id)

        next_timestamp = event.timestamp + timedelta(seconds=1)
        next_event = Event(next_timestamp, EventType.ELEVATOR_CALL, event_description, event.passenger_id, best_elevator_id, source_floor)
        
        self.events_queue.put((next_timestamp, next_event))
        
    def processes_elevator_let_people_get_up(self, event: Event):
        logger.debug("   vamos a dejar subir a la gente")
        now = event.timestamp
        elevator = self.controller.get_elevator(event.elevator_id)
        
        max_passengers_going_in = elevator.current_capacity
        logger.debug("   ascensor %s tiene capacidad de %s", event.elevator_id, max_passengers_going_in)
        logger.debug("   pasajeros esperando en la cola: %s", self.waiting_passengers.get_queue_length(Elevator.id_to_index(event.elevator_id), event.floor))
        
        total_passengers_in = 0
        for i in range(max_passengers_going_in):
            logger.debug("    sacando gente de la cola de espera")
            passenger_id = self.waiting_passengers.dequeue_passenger(Elevator.id_to_index(event.elevator_id), event.floor)
            if passenger_id is None:
                break
            
            logger.debug("   se sube pasajero id:%s", passenger_id)
            elevator.passenger_goes_in(passenger_id)
            elevator.add_stop(self.passengers[passenger_id].destination_floor)
            logger.debug("   ascensor tiene %s pax. %s", elevator.passengers_inside, elevator.passengers_inside_set)
            total_passengers_in += 1
            
            logger.info("EVENTO: %s - Pasajero id:%s sube al ascensor %s", event.timestamp.strftime('%H:%M:%S'), passenger_id, event.elevator_id)
    
        cola_id = (Elevator.id_to_index(event.elevator_id), event.floor)
        if self.waiting_passengers.get_queue_length(*cola_id) > 0:
            logger.debug("    Quedó gente esperando. Volvemos a llamar al ascensor.")
            pasajero_abandonado = self.waiting_passengers.queues[cola_id][0]
            event_description = f"Re-llamada en piso {event.floor} por falta de espacio"
            next_timestamp = now + timedelta(seconds=5) 
            next_event = Event(next_timestamp, EventType.ELEVATOR_CALL, event_description, pasajero_abandonado, event.elevator_id, event.floor)
            self.events_queue.put((next_timestamp, next_event))
        
        logger.debug("   total_passengers_in: %s", total_passengers_in)
        
        event_description = f"Cerrando puerta ascensor {event.elevator_id}"
        next_timestamp = now + timedelta(seconds=SECONDS_TO_GET_DOWN*total_passengers_in)
        next_event = Event(next_timestamp, EventType.ELEVATOR_CLOSES_DOOR, event_description, 0, event.elevator_id, event.floor)
        self.events_queue.put((next_timestamp, next_event))
        
    def processes_elevator_closes_door(self, event: Event):
        logger.debug("   cerrando puerta")
        now = event.timestamp
        elevator = self.controller.get_elevator(event.elevator_id)

        logger.debug("   ¿a donde vamos?:%s", elevator.floor_stops)

        # Reflejo físico de reapertura en el simulador
        if elevator.current_floor in elevator.floor_stops:
            logger.debug("   Llamada tardía: reabriendo puertas en el mismo piso")
            event_description = f"Ascensor {event.elevator_id} reabriendo puerta en piso {event.floor}"
            next_event = Event(now, EventType.ELEVATOR_OPENS_DOOR, event_description, 0, event.elevator_id, event.floor)
            self.events_queue.put((now, next_event))
            return

        # --- AQUÍ OCURRE LA MAGIA DEL SRP ---
        # El controlador decide hacia dónde ir. La simulación ya no sabe nada de enrutamiento.
        next_floor = self.controller.decide_next_move(event.elevator_id)

        if next_floor is None:
            logger.debug("   Ascensor %s goes to IDLE", event.elevator_id)
            return

        e_id = event.elevator_id
        if next_floor < 1:
            raise ElevatorOutOfBoundsError("Se nos fue el Ascensor al -1")
        elif next_floor > TOTAL_FLOORS:
            raise ElevatorOutOfBoundsError("Se nos fue el Ascensor al cielo")
            
        event_description = f"Ascensor {e_id} cambiando a piso {next_floor}"
        next_timestamp = now + timedelta(seconds=SECONDS_PER_FLOOR+1)
        next_event = Event(next_timestamp, EventType.ELEVATOR_IN_FLOOR, event_description, 0, e_id, next_floor)
        self.events_queue.put((next_timestamp, next_event)) 
    
    def processes_person_goes_home(self, event: Event):
        start_time = self.trip_start_times.pop(event.passenger_id, None)
        if start_time:
            duracion = (event.timestamp - start_time).total_seconds()
            self.trip_durations.append(duracion)
            logger.debug("    [MÉTRICA] Pasajero %s llegó a casa. Tiempo total: %ss", event.passenger_id, duracion)

    def run(self):
        logger.info("SIMULACION INICIADA")
        while not self.events_queue.empty():
            timestamp, event = self.events_queue.get()
            self.process_event(event)
        logger.info("FIN SIMULACION")

        # --- REPORTE DE MÉTRICAS USANDO LOGGER.INFO Y EVALUACIÓN PEREZOSA ---
        print("\n" + "="*40)
        print("REPORTE DE RENDIMIENTO DE ASCENSORES")
        print("="*40)
        
        if self.trip_durations:
            total_viajes = len(self.trip_durations)
            avg_seconds = sum(self.trip_durations) / total_viajes
            max_seconds = max(self.trip_durations)
            
            minutos = int(avg_seconds // 60)
            segundos = int(avg_seconds % 60)
            
            print(f"Total de viajes completados  : {total_viajes}")
            print(f"Tiempo Promedio (Call->Dest) : {minutos} min y {segundos} seg ({avg_seconds:.2f}s)")
            print(f"El viaje más lento tardó     : {int(max_seconds // 60)} min y {int(max_seconds % 60)} seg")
        else:
            logger.info("No se completó ningún viaje.")
        print("="*40 + "\n")

if __name__ == "__main__":
    simulation = Simulation()
    simulation.setup(TOTAL_ELEVATORS, TOTAL_FLOORS, TOTAL_PASSENGERS)
    simulation.run()