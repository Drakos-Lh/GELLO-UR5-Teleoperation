from dynamixel_sdk import PortHandler, PacketHandler, COMM_SUCCESS

PORT = "/dev/ttyUSB0"
BAUDRATES = [57600, 115200, 1000000]
MOTOR_IDS = range(1, 13)

port = PortHandler(PORT)
packet = PacketHandler(2.0)

if not port.openPort():
    raise RuntimeError(f"Cannot open {PORT}")

try:
    for baudrate in BAUDRATES:
        if not port.setBaudRate(baudrate):
            print(f"Cannot set baudrate: {baudrate}")
            continue

        print(f"\nScanning at {baudrate} bps...")

        found = []

        for motor_id in MOTOR_IDS:
            model, result, error = packet.ping(port, motor_id)

            if result == COMM_SUCCESS:
                found.append(motor_id)
                print(
                    f"Motor ID: {motor_id}, "
                    f"Model: {model}, "
                    f"Error: {error}"
                )

        print(f"Detected IDs: {found}")

finally:
    port.closePort()