import numpy as np
from dynamixel_sdk import PortHandler, PacketHandler, COMM_SUCCESS

PORT = "/dev/ttyUSB0"
BAUDRATE = 57600

# Actual GELLO calibration results
OFFSETS = np.array([1, 3, 2, 2, 2, 2]) * np.pi / 2
SIGNS = np.array([1, 1, -1, 1, 1, 1])

# Official UR reference configuration
REFERENCE = np.deg2rad([0, -90, 90, -90, -90, 0])

port = PortHandler(PORT)
packet = PacketHandler(2.0)

if not port.openPort():
    raise RuntimeError("Cannot open serial port")

try:
    if not port.setBaudRate(BAUDRATE):
        raise RuntimeError("Cannot set baud rate")

    raw_angles = []

    for motor_id in range(1, 7):
        position, result, error = packet.read4ByteTxRx(
            port, motor_id, 132
        )

        if result != COMM_SUCCESS or error != 0:
            raise RuntimeError(f"Motor {motor_id} read failed")

        if position >= 2**31:
            position -= 2**32

        raw_angles.append(position * 2 * np.pi / 4096)

    raw_angles = np.array(raw_angles)

    # GELLO joint mapping
    mapped = SIGNS * (raw_angles - OFFSETS)

    # Difference from the reference configuration
    errors = mapped - REFERENCE

    print("\nGELLO Joint Mapping Verification")
    print("=" * 70)
    print("Joint | Raw(deg) | Mapped(deg) | Reference(deg) | Error(deg)")

    for i in range(6):
        print(
            f"J{i+1}    | "
            f"{np.rad2deg(raw_angles[i]):8.2f} | "
            f"{np.rad2deg(mapped[i]):11.2f} | "
            f"{np.rad2deg(REFERENCE[i]):14.2f} | "
            f"{np.rad2deg(errors[i]):9.2f}"
        )

    print("=" * 70)

finally:
    port.closePort()