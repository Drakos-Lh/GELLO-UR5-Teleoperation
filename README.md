# GELLO-UR5 Teleoperation

GELLO-based teleoperation system for UR5 robotic manipulators.

## Demo: GELLO–UR5e Teleoperation

Real-time teleoperation of a simulated UR5e robotic arm
using a physical GELLO controller.

### Experiment 01 — MuJoCo Simulation

https://github.com/user-attachments/assets/94ca0577-3454-4388-bb81-96d067d19388





## Project Overview

This project implements a GELLO-based robotic teleoperation
system using Dynamixel motors, Python, and MuJoCo simulation.

## Hardware

- GELLO controller (6 joints + gripper)
- Dynamixel XL330 motors
- Ubuntu workstation
- Universal Robots UR5 (real-robot integration pending)

## Software

- Python 3.11
- Dynamixel SDK
- GELLO Software
- MuJoCo 4.0.0
- ZMQ
- ur_rtde

## Progress

- [x] Python environment setup
- [x] GELLO USB communication
- [x] Dynamixel motor discovery
- [x] Joint position reading
- [x] Joint offset calibration
- [x] Real-time joint monitoring
- [x] GELLO-MuJoCo teleoperation
- [ ] Real UR5 communication
- [ ] Real UR5 teleoperation

## Simulation

Terminal 1:

    python experiments/launch_nodes.py --robot sim_ur

Terminal 2:

    python experiments/run_env.py --agent=gello --gello-port /dev/ttyUSB0

Run these commands from the separately installed upstream
gello_software repository after configuring the GELLO hardware.

## Results

Successfully implemented real-time teleoperation of a
simulated UR5e robot using the physical GELLO controller.

## References

Original GELLO project:
https://github.com/wuphilipp/gello_software

## Status

Experiment 01 completed on November 11, 2026.

Real UR5 integration is the next development milestone.
