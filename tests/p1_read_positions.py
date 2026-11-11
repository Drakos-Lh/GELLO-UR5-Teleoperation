from dynamixel_sdk import PortHandler, PacketHandler, COMM_SUCCESS
import math

# Hardware configuration
PORT = "/dev/ttyUSB0"
BAUDRATE = 57600
MOTOR_IDS = range(1, 8)

# XL330 control table
ADDR_TORQUE_ENABLE = 64
ADDR_PRESENT_POSITION = 132

port = PortHandler(PORT)
packet = PacketHandler(2.0)

if not port.openPort():
    raise RuntimeError("Failed to open serial port")

if not port.setBaudRate(BAUDRATE):
    port.closePort()
    raise RuntimeError("Failed to set baud rate")

print("\nGELLO Joint Position Reading")
print("=" * 65)

try:
    for motor_id in MOTOR_IDS:

        # Read torque enable state
        torque, result, error = packet.read1ByteTxRx(
            port, motor_id, ADDR_TORQUE_ENABLE
        )

        if result != COMM_SUCCESS or error != 0:
            print(f"Motor {motor_id}: Torque read failed")
            continue

        # Read encoder position
        position, result, error = packet.read4ByteTxRx(
            port, motor_id, ADDR_PRESENT_POSITION
        )

        if result != COMM_SUCCESS or error != 0:
            print(f"Motor {motor_id}: Position read failed")
            continue

        # Convert unsigned 32-bit value to signed integer
        if position >= 2**31:
            position -= 2**32

        # Convert encoder counts to radians
        angle_rad = position * 2 * math.pi / 4096

        # Convert radians to degrees
        angle_deg = math.degrees(angle_rad)

        print(
            f"Motor {motor_id} | "
            f"Torque: {torque} | "
            f"Raw: {position:8d} | "
            f"Angle: {angle_rad:8.3f} rad | "
            f"{angle_deg:8.2f} deg"
        )

finally:
    port.closePort()

print("=" * 65)
print("Reading completed.")