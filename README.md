# ElevatorSimulation - Simulador de Ascensores

## 🚀 Descripción general

`ElevatorSimulation` es un simulador de tráfico de ascensores diseñado para modelar un edificio con múltiples ascensores y pasajeros. El proyecto combina un motor de simulación orientado a eventos con un controlador inteligente de ascensores, una gestión detallada de estados de pasajeros y un flujo de trabajo físico de llamadas y embarque.

Este sistema no solo mueve ascensores de piso en piso; también simula el ciclo completo de una jornada de trabajo:
- llegada de pasajeros desde planta baja,
- selección del mejor ascensor,
- embarque y desembarque,
- ida al trabajo,
- retorno a casa,
- métricas de rendimiento.

## 🌟 Características principales

- Simulación de ascensores con estado físico: `IDLE`, `MOVING`, `DOORS_OPENING`, `DOORS_OPEN`, `DOORS_CLOSING`
- Controlador inteligente con algoritmo de selección:
  - Atención a ascensores en la misma dirección
  - Bonificación para ascensores ociosos
  - Penalización para ascensores en dirección equivocada
  - Cálculo basado en distancia
- Modelo de pasajeros con Máquina de Estados Finita (FSM):
  - `AT_HOME` → `WAITING_ELEVATOR` → `IN_ELEVATOR` → `WORKING` → regreso
- Eventos programados en cola prioritaria para simular tiempos reales de trayecto
- Manejo de colas de espera, botones de piso y filas físicas en el pasillo
- Métricas finales de rendimiento: tiempo promedio de viaje y viaje más lento

## 🧩 Arquitectura del proyecto

### Archivos clave

- `simulation.py`
  - Motor principal de la simulación
  - Genera pasajeros, programa eventos y ejecuta el ciclo de reloj
  - Reporta métricas al final de la simulación

- `controller.py`
  - Controlador de la flota de ascensores
  - Selecciona el mejor ascensor para una llamada
  - Decide el siguiente piso de movimiento

- `elevator.py`
  - Modelo de ascensor con estados, dirección, paradas y capacidad
  - Lógica de transición de estado y control de paradas

- `passenger.py`
  - Modelo de pasajero con arrival time aleatorio
  - FSM que valida cambios de estado

- `event.py`
  - Tipos de evento y ordenación de eventos por timestamp

- `waitingqueue.py`
  - Simulación de botones de llamada por ascensor y piso

- `exceptions.py`
  - Errores específicos del simulador

## 🧠 Lógica de la simulación

1. Se crean `TOTAL_PASSENGERS` pasajeros con destino aleatorio en pisos superiores.
2. Cada pasajero recibe una `arrival_time` aleatoria alrededor de la mañana.
3. Al llegar, el pasajero solicita un ascensor y presiona el botón de piso.
4. El `ElevatorController` elige el ascensor óptimo con base en dirección y distancia.
5. El ascensor se mueve, abre puertas, descarga pasajeros y recoge nuevos.
6. Cada viaje se registra para calcular métricas de rendimiento.
7. Los pasajeros vuelven a casa al terminar su jornada laboral y el ciclo se repite.

## ⚙️ Configuración y ejecución

### Requisitos

- Python 3.x
- `numpy`

### Instalación rápida

```bash
pip install numpy
```

### Ejecutar la simulación

```bash
python simulation.py
```

## 📊 Valores por defecto

Estos valores están definidos en `simulation.py` y representan un escenario realista de prueba:

- `TOTAL_ELEVATORS = 8`
- `TOTAL_FLOORS = 22`
- `TOTAL_PASSENGERS = 500`
- `SECONDS_PER_FLOOR = 2`
- `SECONDS_TO_OPEN_DOOR = 2`
- `SECONDS_FOR_ACELERATION = 1`
- `SECONDS_TO_CLOSE_DOOR = 4`
- `SECONDS_TO_GET_DOWN = 0.2`
- `ELEVATOR_MAX_CAPACITY = 15`

## 📌 Flujo de eventos

El simulador avanza con eventos en cola prioritaria:

- `ARRIVAL`: pasajero llega y pide ascensor
- `ELEVATOR_CALL`: ascensor es llamado a un piso
- `ELEVATOR_IN_FLOOR`: ascensor llega a un piso
- `ELEVATOR_OPENS_DOOR`: puertas comienzan a abrir
- `ELEVATOR_LET_PEOPLE_GET_DOWN`: personas bajan del ascensor
- `PERSON_GOES_TO_WORK`: pasajero llega al trabajo
- `ELEVATOR_LET_PEOPLE_GET_UP`: personas suben al ascensor
- `ELEVATOR_CLOSES_DOOR`: puertas se cierran
- `PERSON_GOES_HOME`: pasajero regresa a casa
- `PERSON_FINISHES_WORK`: pasajero termina jornada y vuelve a pedir ascensor

## 🚦 Casos de uso ideales

- Probar estrategias de despacho de ascensores
- Evaluar rendimiento bajo alta carga de pasajeros
- Analizar cómo impacta la capacidad y velocidad en el tiempo de viaje
- Simular edificios con varios ascensores y múltiples llamados simultáneos

## 💡 Qué hace especial este proyecto

- No es solo un simulador de ascensores: es un modelo de flujo completo de pasajeros, con estado físico, regreso a casa y métricas reales.
- El controlador mantiene separación de responsabilidades: la simulación maneja eventos, el controlador decide movimiento.
- La simulación respeta la física del edificio y la experiencia de usuario: filas FIFO en el pasillo, re-llamadas cuando un ascensor está lleno, botones apagados y encendidos.

## 📝 Sugerencias de mejora

- Agregar visualización de ascensores y pisos
- Implementar diferentes políticas de despacho (cercano, round-robin, prioridad de carga)
- Añadir más tipos de pasajeros y horarios de llegada variables
- Registrar métricas más detalladas por ascensor y por piso

## 🔎 Nota final

Este proyecto es una base potente para experimentar con sistemas de movilidad vertical. Si quieres, puedo ayudarte además a convertirlo en un dashboard interactivo, incluir gráficos de tiempos de espera o desarrollar una versión con UI web.
