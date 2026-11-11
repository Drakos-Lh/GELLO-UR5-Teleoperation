from dynamixel_sdk import PortHandler, PacketHandler, COMM_SUCCESS
import time
import math
import csv

PORT = "/dev/ttyUSB0"
BAUDRATE = 57600
MOTOR_IDS = range(1, 8)

ADDR_PRESENT_POSITION = 132

port = PortHandler(PORT)
packet = PacketHandler(2.0)

if not port.openPort():
    raise RuntimeError("Cannot open serial port")

if not port.setBaudRate(BAUDRATE):
    port.closePort()
    raise RuntimeError("Cannot set baud rate")

print("GELLO Real-time Joint Monitoring")
print("Press Ctrl+C to stop.")
print("-" * 85)

try:
    with open("p1_joint_data.csv", "w", newline="") as f:

        writer = csv.writer(f)
        writer.writerow(["timestamp"] + [f"motor_{i}" for i in MOTOR_IDS])

        while True:
            start = time.monotonic()

            positions = []

            for motor_id in MOTOR_IDS:

                pos, result, error = packet.read4ByteTxRx(
                    port, motor_id, ADDR_PRESENT_POSITION
                )

                if result != COMM_SUCCESS or error != 0:
                    positions.append(None)
                    continue

                if pos >= 2**31:
                    pos -= 2**32

                positions.append(pos)

            # Save raw encoder positions
            writer.writerow([time.time()] + positions)
            f.flush()

            # Convert to degrees for display
            angles = [
                math.degrees(p * 2 * math.pi / 4096)
                if p is not None else None
                for p in positions
            ]

            display = " | ".join(
                f"M{i}: {angle:7.2f}°" if angle is not None
                else f"M{i}: ERROR"
                for i, angle in enumerate(angles, start=1)
            )

            print("\r" + display, end="", flush=True)

            # Target sampling interval: 0.2 s
            time.sleep(max(0, 0.2 - (time.monotonic() - start)))

except KeyboardInterrupt:
    print("\nMonitoring stopped.")

finally:
    port.closePort()
    print("Data saved to p1_joint_data.csv")