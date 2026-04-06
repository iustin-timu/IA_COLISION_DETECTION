"""
Tema A - Evitare cu recuperare
IA Lab 06 - Inteligență Artificială 2025-2026
"""

import random
import time
from enum import Enum

from coppeliasim_zmqremoteapi_client import RemoteAPIClient


V_FORWARD = 2.0
V_BACKWARD = -2.0
V_TURN = 2.0

STOP_DISTANCE = 0.5
BACKWARD_TIME = 1.0
TURN_TIME = 1.57
CONTROL_DT = 0.05
SENSOR_MAX = 1.0

FRONT_SENSORS = [2, 3, 4, 5]


class RobotState(Enum):
    FORWARD = "FORWARD"
    BACKWARD = "BACKWARD"
    TURNING = "TURNING"


def set_velocity(sim, left_motor, right_motor, v_left, v_right):
    sim.setJointTargetVelocity(left_motor, v_left)
    sim.setJointTargetVelocity(right_motor, v_right)


def stop_robot(sim, left_motor, right_motor):
    set_velocity(sim, left_motor, right_motor, 0.0, 0.0)


def get_min_front_distance(sim, sensors, front_indices):
    min_dist = SENSOR_MAX
    for idx in front_indices:
        result, distance, *_ = sim.readProximitySensor(sensors[idx])
        if result and distance < min_dist:
            min_dist = distance
    return min_dist


def next_state(current_state, dist_front, state_timer):
    if current_state == RobotState.FORWARD:
        if dist_front < STOP_DISTANCE:
            return RobotState.BACKWARD
        return RobotState.FORWARD

    if current_state == RobotState.BACKWARD:
        if state_timer >= BACKWARD_TIME:
            return RobotState.TURNING
        return RobotState.BACKWARD

    if current_state == RobotState.TURNING:
        if state_timer >= TURN_TIME:
            return RobotState.FORWARD
        return RobotState.TURNING

    return RobotState.FORWARD


def main():
    client = RemoteAPIClient()
    sim = client.require('sim')

    left_motor = sim.getObject('/PioneerP3DX/leftMotor')
    right_motor = sim.getObject('/PioneerP3DX/rightMotor')
    sensors = [
        sim.getObject(f'/PioneerP3DX/ultrasonicSensor[{i}]')
        for i in range(16)
    ]

    state = RobotState.FORWARD
    state_start_time = 0.0
    turn_direction = "DREAPTA"

    sim.startSimulation()
    time.sleep(0.5)

    print("Tema A pornita. Ctrl+C pentru oprire.")

    try:
        while True:
            sim_time = sim.getSimulationTime()
            dist_front = get_min_front_distance(sim, sensors, FRONT_SENSORS)
            state_timer = sim_time - state_start_time

            new_state = next_state(state, dist_front, state_timer)

            if new_state != state:
                state = new_state
                state_start_time = sim_time
                state_timer = 0.0

                if state == RobotState.BACKWARD:
                    turn_direction = random.choice(["STANGA", "DREAPTA"])

            if state == RobotState.FORWARD:
                set_velocity(sim, left_motor, right_motor, V_FORWARD, V_FORWARD)

            elif state == RobotState.BACKWARD:
                set_velocity(sim, left_motor, right_motor, V_BACKWARD, V_BACKWARD)

            elif state == RobotState.TURNING:
                if turn_direction == "STANGA":
                    set_velocity(sim, left_motor, right_motor, -V_TURN, V_TURN)
                else:
                    set_velocity(sim, left_motor, right_motor, V_TURN, -V_TURN)

            print(
                f"[{state.value:<8}] "
                f"dist_front={dist_front:.3f} m   "
                f"timer={state_timer:.2f}s   "
                f"viraj_dir={turn_direction}"
            )

            time.sleep(CONTROL_DT)

    except KeyboardInterrupt:
        print("\nOprire manuala.")

    finally:
        stop_robot(sim, left_motor, right_motor)
        sim.stopSimulation()
        print("Simulare oprita.")


if __name__ == '__main__':
    main()