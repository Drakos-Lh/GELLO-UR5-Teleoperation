import time
import numpy as np
from gello.agents.gello_agent import GelloAgent

PORT = "/dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTC0ITWI-if00-port0"

agent = GelloAgent(port=PORT)

print("GELLO Dynamic Test")
print("Move one joint or the gripper.")
print("Press Ctrl+C to stop.\n")

try:
    while True:
        joints = agent.act({})

        angles = np.degrees(joints[:6])
        gripper = joints[6]

        print(
            "Joints:",
            np.round(angles, 2),
            "| Gripper:",
            round(float(gripper), 3),
        )

        time.sleep(0.2)

except KeyboardInterrupt:
    print("\nTest completed.")