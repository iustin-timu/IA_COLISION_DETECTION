from coppeliasim_zmqremoteapi_client import RemoteAPIClient

def main():
    client = RemoteAPIClient()
    sim = client.require('sim')

    print("Conexiune stabilita!")

    robot = sim.getObject('/PioneerP3DX')
    left_motor = sim.getObject('/PioneerP3DX/leftMotor')
    right_motor = sim.getObject('/PioneerP3DX/rightMotor')
    sensors = [sim.getObject(f'/PioneerP3DX/ultrasonicSensor[{i}]') for i in range(16)]

    print("Robot:", robot)
    print("Motor stang:", left_motor)
    print("Motor drept:", right_motor)
    print("Senzori:", sensors)

    pos = sim.getObjectPosition(robot, sim.handle_world)
    print(f"Pozitie robot: X={pos[0]:.3f}, Y={pos[1]:.3f}, Z={pos[2]:.3f}")

if __name__ == "__main__":
    main()