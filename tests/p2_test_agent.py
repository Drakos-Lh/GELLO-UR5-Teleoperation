import time
import numpy as np

from gello.agents.gello_agent import GelloAgent

PORT = "/dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTC0ITWI-if00-port0"

print("Initializing GELLO Agent...")

agent = GelloAgent(port=PORT)

print("GELLO Agent initialized successfully.")
print("=" * 60)

for i in range(5):
    joints = agent.act({})

    print(f"\nReading {i + 1}/5")

    for j in range(6):
        print(
            f"J{j+1}: {joints[j]:8.3f} rad "
            f"({np.degrees(joints[j]):7.2f} deg)"
        )

    print(f"Gripper: {joints[6]:.3f}")

    time.sleep(0.5)

print("\nTest completed.")