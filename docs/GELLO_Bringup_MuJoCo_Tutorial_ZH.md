# GELLO–UR5 装机与 MuJoCo 仿真实验讲义

> **Experiment 01 | GELLO–UR5 Teleoperation: System Bring-up & Simulation Validation**  
> 实验日期：2026-11-11  
> 状态：**已在 Ubuntu 实测完成 GELLO → 电脑 → MuJoCo 虚拟 UR5e 的跟随控制**  
> 适用范围：**硬件已组装好的 GELLO 主控设备**、Ubuntu + Conda、官方 `wuphilipp/gello_software` 项目。  
> **不包括**真实 UR5 的网络连接、RTDE 实机运动控制或安全验证。

## 0. 如何使用本讲义

这是一份按 **Homework / Problem** 组织的可复现实验指导书。每个 Problem 包含目标、终端命令、预期现象、验收标准。命令以 2026-11-11 实际走通的流程为依据；少数用于新电脑初始化的命令来自 GELLO 官方 README，已单独注明。

**请区分这两个目录：**

| 目录 | 用途 |
|---|---|
| `~/gello_software/` | 官方 GELLO 源码，运行官方标定及仿真程序 |
| `~/GELLO-UR5-Teleoperation/` | 自己的 GitHub 实验仓库，保存 `tests/`、标定结果、讲义和证据 |

先在新终端设置两个便于复制的变量：

```bash
export GELLO_ROOT="$HOME/gello_software"
export PROJECT_ROOT="$HOME/GELLO-UR5-Teleoperation"
export GELLO_PORT="/dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTC0ITWI-if00-port0"
```

> `GELLO_PORT` 是**本次实测设备**的路径。其他设备应先执行第 2 节检查后再替换。以下 `tests/` 命令假定自己的实验仓库中已保存测试脚本；若还没有，请从原电脑 `~/gello_software/gello/test/` 复制。所有测试程序的内容以实际归档版本为准，讲义不会假称这些测试脚本属于官方 GELLO 仓库。

**安全提示**：本讲义的电机扫描、角度读取和标定不需要连接真实 UR5。实验前确认 GELLO 电机的外部供电电压、接线及机械稳定性；不得强行扳动受限关节。最后的 `run_env.py` 会**控制仿真机器人运动**，不是只读命令。实际 UR5 不能直接套用该仿真启动流程。

---

## Problem 0 — Environment Setup：环境准备

### P0(a) 下载官方项目（新电脑首次安装时执行）

已下载并安装的电脑**跳过此节，不需要重新克隆**。

```bash
cd ~
git clone --recurse-submodules https://github.com/wuphilipp/gello_software.git
cd ~/gello_software
git submodule update --init --recursive
```

建立 Conda 环境（本次采用 Python 3.11；官方 README 也以 Python 3.11 为安装示例）：

```bash
conda create -n gello python=3.11 -y
conda activate gello
cd ~/gello_software
python -m pip install -r requirements.txt
python -m pip install -e .
python -m pip install -e third_party/DynamixelSDK/python
python -m pip install ur-rtde
```

> `git submodule update` / `pip install` 可能需要网络；安装方式参照官方 README 的 Python 环境安装部分。**已配置成功后不必重复安装。**

### P0(b) 验证 Python 环境

在 VS Code 的 Terminal 中执行：

```bash
conda activate gello
cd ~/gello_software
python --version
python -c "import gello; print('GELLO import OK')"
python -c "import dynamixel_sdk; print('Dynamixel SDK OK')"
python -c "import rtde_control; import rtde_receive; print('UR RTDE OK')"
```

**本次实测：** Python `3.11.18`，三个导入均通过。

**验收：** Python 版本正常、上述模块能够导入；这只验证软件依赖，**不代表硬件通信已成功**。

### P0(c) VS Code 终端与 Conda 的关系

- 推荐 VS Code 打开 `~/gello_software`；在其中使用 **Terminal → New Terminal**。
- 每次新开终端都检查命令行前缀是否为 `(gello)`；若显示 `(base)`，先执行 `conda activate gello`。
- VS Code 里 `Python: Select Interpreter` 也建议选 `gello` 环境，但**终端环境仍应单独检查**。

---

## Problem 1 — GELLO USB 通信与七电机读取

### P1(a) 连接 USB，检查端口与电源

本次设备在 Ubuntu 上通过 FTDI USB 转串口识别为 `/dev/ttyUSB0`。

```bash
ls -l /dev/serial/by-id/
ls -l /dev/ttyUSB* /dev/ttyACM*
```

本次观测到：

```text
usb-FTDI_USB__-__Serial_Converter_FTC0ITWI-if00-port0 -> ../../ttyUSB0
crw-rw---- 1 root dialout ... /dev/ttyUSB0
```

`/dev/ttyACM*` 不存在不构成错误；本机使用 `/dev/ttyUSB0`。**看到串口只说明电脑识别了 USB 通信转换器，不证明电机已经正常供电。** 实验前核对电源规格及状态。

### P1(b) 检查/修复串口权限

```bash
groups
test -r /dev/ttyUSB0 && test -w /dev/ttyUSB0 \
  && echo 'Serial Permission OK' \
  || echo 'Serial Permission DENIED'
```

本次一开始出现 `Serial Permission DENIED`：当前用户不属于 `dialout` 组。可使用：

```bash
sudo usermod -aG dialout "$USER"
```

**推荐注销后重新登录 Ubuntu**，再检查 `groups` 与串口权限。若仅希望在**当前终端**临时启用新组，也可执行：

```bash
newgrp dialout
groups
conda activate gello
```

> `newgrp dialout` 会开启新的 Shell，常见表现是 Conda 前缀从 `(gello)` 变成 `(base)`，此时必须重新 `conda activate gello`。新的 VS Code 终端可能尚未获得新组权限，故长期方案是注销并登录。不要使用 `chmod 777` 或 `sudo python` 绕过权限。

**验收：** 能看到 `dialout`，且输出 `Serial Permission OK`。

### P1(c) 扫描电机 ID 与波特率

这一步用的是我们自己编写、已在本机验证的 `p1_scan_motors.py`，**不是官方脚本**。

**按最初操作路径运行：**

```bash
conda activate gello
cd ~/gello_software/gello/test
python p1_scan_motors.py
```

**如果测试程序已复制到自己的 GitHub 项目，则推荐：**

```bash
conda activate gello
cd ~/gello_software
python ~/GELLO-UR5-Teleoperation/tests/p1_scan_motors.py
```

该测试脚本使用 DYNAMIXEL Protocol 2.0，查询常见波特率 `57600 / 115200 / 1000000` 和 ID `1–12`；它进行 Ping，不写入电机运动目标。若换了一套电机，应先核对协议、供电及脚本扫描范围。

**本次实际扫描结果：**

| ID | DYNAMIXEL Model Number | 成功波特率 |
|---|---:|---:|
| M1–M6 | 1200 | 57600 bps |
| M7 | 1190 | 57600 bps |

`115200` 和 `1000000` 均未扫描到设备。这说明当前通信链路有效，七个独立 ID 均响应。M1–M6 对应机械臂六关节，M7 对应末端机构的关系经过后续动作测试支持。

**验收：** 所需电机全部响应，记录每个 ID、型号和有效波特率。

### P1(d) 单次读取角度与 Torque Enable

```bash
conda activate gello
cd ~/gello_software/gello/test
python p1_read_positions.py
```

本机测得七台电机均可读取 `Present Position`，且 `Torque Enable = 0`。在 XL330 系列控制表中，本次脚本读取地址 `64`（Torque Enable）和 `132`（Present Position），并按 `4096 count/rev` 换算显示角度。**原始编码器角度不等于经过零位标定的 UR5 关节角度**。

**验收：** 七路读取正常，无连续通信错误；力矩状态被记录。

### P1(e) 连续数据采集与物理关节对应

```bash
conda activate gello
cd ~/gello_software/gello/test
python p1_joint_stream.py
```

该脚本每轮读取七路编码器，终端显示角度，并写入 `p1_joint_data.csv`（保存路径取决于启动命令时的**当前工作目录**）。操作时按从底座到末端的顺序逐一缓慢转动，最后按 `Ctrl+C` 结束。

**本次观测：** 转动底座时 M1 变化；操作末端机构时 M7 变化；其余机械关节也已经逐个测试。固定观察方向下，用户观测到顺时针时编码器读数减小，逆时针时增大。**注意顺逆时针取决于观察轴向，此观测不能直接替代 UR5 的关节正方向标定。**

**验收：** 所有关节能被读取；逐关节操作可识别对应通道；数据能保存。

---

## Problem 2 — Joint Calibration：参考姿态、零位与关节映射

### P2(a) 检查官方标定脚本

```bash
conda activate gello
cd ~/gello_software
ls scripts/gello_get_offset.py
python scripts/gello_get_offset.py --help
```

本次确认支持 `--port`、`--start-joints`、`--joint-signs`、`--gripper`。

### P2(b) 摆放参考姿态后计算零位偏移

首先参照 GELLO 官方 UR 机器人标定示意，将 **GELLO 主控机械臂**手动调整至以下已知关节姿态：

```text
[J1, J2, J3, J4, J5, J6] = [0°, -90°, 90°, -90°, -90°, 0°]
```

> 操作 GELLO 时托住机械结构，避免失去支撑。标定需要已知的机械姿态，不是任意摆放后直接运行。这里暂不需要连接真实 UR5。

保持姿态不动，运行本次实测的命令：

```bash
conda activate gello
cd ~/gello_software
python scripts/gello_get_offset.py \
  --port /dev/ttyUSB0 \
  --start-joints 0 -1.57 1.57 -1.57 -1.57 0 \
  --joint-signs 1 1 -1 1 1 1 \
  --gripper
```

**本次实际输出：**

```text
best offsets: ['1.571', '4.712', '3.142', '3.142', '3.142', '3.142']
best offsets function of pi:
  [1*np.pi/2, 3*np.pi/2, 2*np.pi/2, 2*np.pi/2, 2*np.pi/2, 2*np.pi/2]
gripper open (degrees):  203.3546875
gripper close (degrees): 161.5546875
```

因此保存以下**本机标定候选值**：

```python
joint_offsets = (1*np.pi/2, 3*np.pi/2, 2*np.pi/2,
                 2*np.pi/2, 2*np.pi/2, 2*np.pi/2)
joint_signs = (1, 1, -1, 1, 1, 1)
gripper_config = (7, 203.3546875, 161.5546875)
```

核心映射关系：`q_i = sign_i × (raw_angle_i − offset_i)`。这里偏移值按照 GELLO 机械安装结构取 `π/2` 的整数倍，不应直接把手摆放时的每几度误差当作需要修正的硬件偏移。**夹爪两端角度目前仍属于候选配置，需要独立测试行程。**

### P2(c) 检查映射后的角度

保持或重新摆回参考姿态，运行自编脚本：

```bash
conda activate gello
cd ~/gello_software/gello/test
python p2_verify_offsets.py
```

**本次最后一轮参考姿态验证（单位：°）：**

| 关节 | 映射角度 | 参考角度 | 误差 |
|---|---:|---:|---:|
| J1 | +0.53 | 0 | +0.53 |
| J2 | −91.58 | −90 | −1.58 |
| J3 | +89.21 | +90 | −0.79 |
| J4 | −91.67 | −90 | −1.67 |
| J5 | −92.64 | −90 | −2.64 |
| J6 | −2.72 | 0 | −2.72 |

按这些**显示到小数点后两位的数字**计算，平均绝对偏差约 `1.66°`，最大约 `2.72°`。这是对**手动参考姿态**的偏差，不是对虚拟/真实 UR5 的动态跟踪误差。验证完成后**不必一直用手保持参考姿态**；下次开启联动时仍需检查初始姿态匹配。

### P2(d) 将配置加入官方 Agent（仅首次或配置变更时执行）

先在**正确目录**备份：

```bash
cd ~/gello_software
cp gello/agents/gello_agent.py gello/agents/gello_agent.py.bak
```

在 VS Code 中编辑 `~/gello_software/gello/agents/gello_agent.py`，在现有 `PORT_CONFIG_MAP = { ... }` **字典内部**添加（不覆盖其他设备）：

```python
# GELLO for UR5, locally calibrated on 2026-11-11
"/dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTC0ITWI-if00-port0": DynamixelRobotConfig(
    joint_ids=(1, 2, 3, 4, 5, 6),
    joint_offsets=(
        1 * np.pi / 2,
        3 * np.pi / 2,
        2 * np.pi / 2,
        2 * np.pi / 2,
        2 * np.pi / 2,
        2 * np.pi / 2,
    ),
    joint_signs=(1, 1, -1, 1, 1, 1),
    gripper_config=(7, 203.3546875, 161.5546875),  # provisional gripper range
),
```

上面是**需要粘贴到 Python 字典内**的配置片段，不是终端 Shell 命令。编辑完再执行以下可复制的检查：

```bash
conda activate gello
cd ~/gello_software
python -m py_compile gello/agents/gello_agent.py
python -c "from gello.agents.gello_agent import PORT_CONFIG_MAP; print(list(PORT_CONFIG_MAP.keys()))"
```

**本次结果：** 语法检查通过，列表中出现了本机 `FTC0ITWI` 设备路径。

> 自己 GitHub 项目中的 `config/joint_mapping.yaml` 用于**记录参数**，而本次官方非 YAM 路径实际读取的是 `gello_agent.py` 的 `PORT_CONFIG_MAP`。不要误认为写了 YAML 就会自动生效。

### P2(e) 官方 Agent 的静态与动态读取

静态读取（自编测试程序）：

```bash
conda activate gello
cd ~/gello_software
python gello/test/p2_test_agent.py
```

**本次实测：** `Successfully initialized Dynamixel driver`、连续五次读取七维输出，前六个关节为弧度，夹爪归一化位置为第七维。静止时多次读取相同属正常现象。

动态读取：

```bash
conda activate gello
cd ~/gello_software
python gello/test/p2_dynamic_test.py
```

缓慢操作各个关节及夹爪，观察七维数据随动作更新；结束按 `Ctrl+C`。本次观测前六维随关节动作变化；夹爪出现 `0.0 → 0.801 → 0.998 → 1.0` 等值。由于存在 0/1 限幅，**这证明输入发生变化，但不能单凭日志确认夹爪行程已准确标定**。

**P2 验收：** Agent 真正连接到硬件，标定后可输出有效六维关节角度，七维通道可动态读取。不要把 `Using fake Dynamixel driver` 当作通过。

---

## Problem 4 — MuJoCo Simulation：双终端遥操作

> 顺序沿用本次历史记录。P3（真实 UR5 以太网/RTDE）尚未开展，因此先做 P4 仿真。**此节只控制 MuJoCo 虚拟机器人。**

### P4(a) 依赖与机器人模型检查

```bash
conda activate gello
cd ~/gello_software
python -c "import mujoco; print('MuJoCo OK:', mujoco.__version__)"
python -c "from dm_control import mjcf; print('dm_control OK')"
ls -l third_party/mujoco_menagerie/universal_robots_ur5e/ur5e.xml
ls -l third_party/mujoco_menagerie/robotiq_2f85/2f85.xml
```

**本次实际结果：** `MuJoCo 4.0.0`、`dm_control OK`、两个模型 XML 均存在。官方 `sim_ur` 使用 UR5e + Robotiq 2F85 模型，**不能把这一步描述为真实 UR5 已验证**。

### P4(b) 终端 A：启动虚拟机器人服务器

在 VS Code 打开**第一个终端**：

```bash
conda activate gello
cd ~/gello_software
python experiments/launch_nodes.py --robot sim_ur
```

**预期现象：** 弹出 MuJoCo 仿真窗口，可看到虚拟 UR5e。终端可能不断输出：

```text
Timeout in ZMQLeaderServer serve
```

在本次实验中，该提示出现在**尚无控制端请求**的阶段；不应仅凭它就认定仿真失败。**让终端 A 保持运行**，不要为了等待命令结束而关闭它。

### P4(c) 终端 B：先只读验证 ZMQ 通信

新开**第二个终端**（终端 A 不关闭）：

```bash
conda activate gello
cd ~/gello_software
timeout 5s python -u -c "from gello.zmq_core.robot_node import ZMQClientRobot; r = ZMQClientRobot(port=6001); print('Simulation DOFs:', r.num_dofs()); print('Joint states:', r.get_joint_state())"
```

**本次实际结果：** `Simulation DOFs: 7`，并能读取形如 `[0, 0.030, 0.009, ...]` 的七维仿真状态。这只证明 ZMQ 只读通信正常，**还没有证明 GELLO 跟随**。

### P4(d) 开启 GELLO 控制端，实现仿真跟随

**运行前检查：**

1. 终端 A 的 MuJoCo 窗口与服务器仍正常运行。
2. 此时没有其他读取程序占用 GELLO 串口。
3. 终端 B 显示 `(gello)`，且 `groups` 包含 `dialout`，串口读写权限通过。
4. 将 GELLO 缓慢调整到接近参考姿态 `[0°, −90°, +90°, −90°, −90°, 0°]`，降低初始化时的姿态差异。
5. 不要将任何真实 UR5 连接为这一步的控制目标。

在**终端 B**执行（注意最后的 `--gello-port`）：

```bash
conda activate gello
cd ~/gello_software
python experiments/run_env.py \
  --agent=gello \
  --gello-port /dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTC0ITWI-if00-port0
```

**成功判据：**

- 终端显示 `Successfully initialized Dynamixel driver ...`，而非 `Using fake Dynamixel driver`。
- 程序通过起始姿态检查，进入正常控制流程。
- 缓慢转动 GELLO 的 J1、J2，MuJoCo 窗口内相应关节出现跟随；松开或反向运动时，仿真响应与操作相符。

**本次实际结果：** 用户确认“可以跟随”。因此已完成**功能层面的初步仿真遥操作验证**。未测量控制延迟、定量跟踪误差、全范围碰撞安全，也未完成真实 UR5 联调。

结束实验时：先在**终端 B** `Ctrl+C` 结束控制程序，再在**终端 A** `Ctrl+C` 停止仿真服务器。

---

## 5. 本次遇到的故障与排查顺序

| 现象 | 本次原因或判断 | 处理方式 |
|---|---|---|
| `ModuleNotFoundError: dynamixel_sdk` | 在 `(base)` 环境启动自编脚本 | `conda activate gello` 后重新运行 |
| USB 出现 `/dev/ttyUSB0` 但 Ping 全空 | USB 识别不代表电机供电/协议匹配；本次后来成功扫描到七个电机 | 先查供电，再核对波特率、ID、协议及接线 |
| `Serial Permission DENIED` | 用户不在 `dialout` 组 | `sudo usermod -aG dialout "$USER"`；注销重新登录 |
| 新 VS Code 终端再次 `Permission denied` | 使用 `newgrp` 后，新终端尚未继承用户组权限 | 在出错终端检查 `groups`、串口权限；建议重新登录系统 |
| `Using fake Dynamixel driver` | 本次 `run_env.py` 访问串口失败后回退到 Fake Driver | **停止控制端**，恢复权限、确认 `Successfully initialized ...` 后重试 |
| `Timeout in ZMQLeaderServer serve` | 仿真服务端等待请求；本次出现后仍可正常工作 | 保持终端 A，终端 B 进行 ZMQ 只读验证 |
| 提示关节 `delta` 太大、无法进入跟随 | GELLO 当前姿态与仿真起始姿态相差过大；Fake Driver 也可能制造虚假偏差 | 先排除 Fake Driver，再将 GELLO 调整接近参考姿态 |
| `Gripper` 经常为 0 或 1 | 夹爪归一化值可能被裁剪 | 单独检查 M7 的原始角度及实际开合端点 |

常用自查命令（可复制）：

```bash
conda activate gello
python -c "import sys; print(sys.executable)"
groups
ls -l /dev/serial/by-id/
test -r /dev/ttyUSB0 && test -w /dev/ttyUSB0 \
  && echo 'Serial Permission OK' || echo 'Serial Permission DENIED'
```

---

## 6. 下次复现实验：最短启动路径（已经完成标定的同一台设备）

**已安装、已标定、官方 `gello_agent.py` 配置仍在、串口权限已生效时**，可跳过 P0–P2，从以下步骤开始：

**终端 A：**

```bash
conda activate gello
cd ~/gello_software
python experiments/launch_nodes.py --robot sim_ur
```

**终端 B（先检查串口权限、确认 GELLO 初始姿态，再启动）：**

```bash
conda activate gello
cd ~/gello_software
groups
test -r /dev/ttyUSB0 && test -w /dev/ttyUSB0 \
  && echo 'Serial Permission OK' || echo 'Serial Permission DENIED'
python experiments/run_env.py \
  --agent=gello \
  --gello-port /dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTC0ITWI-if00-port0
```

只有看到真实电机初始化成功、仿真正确跟随，才算复现成功。

---

## 7. 实验成果与证据归档

建议在**自己的** `GELLO-UR5-Teleoperation` 项目中保存：

```text
GELLO-UR5-Teleoperation/
├── README.md
├── config/
│   └── joint_mapping.yaml
├── tests/
│   ├── p1_scan_motors.py
│   ├── p1_read_positions.py
│   ├── p1_joint_stream.py
│   ├── p2_verify_offsets.py
│   ├── p2_test_agent.py
│   └── p2_dynamic_test.py
├── docs/
│   └── GELLO_Bringup_MuJoCo_Tutorial_ZH.md
└── evidence/
    └── （演示视频/截图，上传前核对权限及体积）
```

**可选：保存设备特定配置的差异**（在本机的官方项目中执行，上传前审查内容）：

```bash
cd ~/gello_software
git diff -- gello/agents/gello_agent.py
```

> 不建议直接把整份第三方 GELLO 官方仓库作为自己的原创成果上传；自己的仓库保存自编测试、设备配置、讲义、实验结果，并链接上游来源即可。

### 将讲义添加到自己的 GitHub 仓库

假设讲义已经下载到 `~/Downloads/GELLO_Bringup_MuJoCo_Tutorial_ZH.md`：

```bash
cd ~/GELLO-UR5-Teleoperation
mkdir -p docs
cp ~/Downloads/GELLO_Bringup_MuJoCo_Tutorial_ZH.md docs/
git status
git add docs/GELLO_Bringup_MuJoCo_Tutorial_ZH.md
git diff --cached --stat
git commit -m "docs: add GELLO bring-up and MuJoCo simulation tutorial"
git push
```

如果已在 VS Code 中**手工创建并保存**了该文件，则跳过 `cp`，直接从 `git status` 开始。

可选：在项目主页 `README.md` 中添加一行 Markdown 链接：

```markdown
[中文装机与 MuJoCo 仿真实验讲义](docs/GELLO_Bringup_MuJoCo_Tutorial_ZH.md)
```

随后：

```bash
cd ~/GELLO-UR5-Teleoperation
git add README.md
git commit -m "docs: link Chinese GELLO setup tutorial"
git push
```

**上传前检查：**不要提交账号令牌、密钥、私人 IP 或未经允许公开的实验室设备资料；视频较大时可选择压缩或使用 Git LFS。当前实机 UR5 尚未建立网络通信，应在 README 中明确写作 *pending*。

---

## 8. 已完成与未完成的边界

**已实测完成：**

- Ubuntu + Conda 中 Python、DYNAMIXEL SDK、GELLO、RTDE 包的导入。
- FTDI 串口识别与 `dialout` 权限恢复。
- 七个电机的 Ping 扫描（57600 bps）、原始编码器读数和动态变化。
- 六关节参考姿态的离散零位偏移标定，以及官方 `GelloAgent` 的七维读取。
- MuJoCo UR5e + Robotiq 2F85 模型加载，ZMQ 七维状态读取。
- **实体 GELLO 控制 MuJoCo 虚拟 UR5e 的初步实时跟随。**

**尚未完成：**

- 真实 UR5 的 Ethernet / RTDE 通信与动作验证。
- 严格的全关节动态映射误差、延迟、丢帧、边界工况测试。
- M7 夹爪开闭端点的独立精确标定。
- 可复现性增强：固定官方仓库 commit / 锁定所有软件依赖版本。

---

## 9. 资料来源与致谢

- GELLO 项目主页：https://wuphilipp.github.io/gello_site/
- GELLO 官方软件仓库及安装/标定/仿真说明：https://github.com/wuphilipp/gello_software
- GELLO 官方硬件仓库：https://github.com/wuphilipp/gello_mechanical
- 本人实验仓库：https://github.com/Drakos-Lh/GELLO-UR5-Teleoperation
- 本文的**实测结果及故障记录**来自 2026-11-11 GELLO 装机对话与终端历史，安装与官方参数接口参考上游仓库。两个来源在正文中已区分。许可与原项目归属以对应上游仓库为准。

---

**版本记录：** `v1.0` — 2026-11-11 仿真遥操作成功后的实验讲义；涵盖上传 GitHub **之前**完成的装机与 MuJoCo 调试过程。
