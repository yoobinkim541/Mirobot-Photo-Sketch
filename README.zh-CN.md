# Mirobot Photo Sketch

[한국어](README.md) | [English](README.en.md) | **简体中文** | [日本語](README.ja.md)

<img src="assets/app_icon_256.png" width="128" alt="应用图标：机械臂用画笔在画架的画布上作画">

[![CI](https://github.com/yoobinkim541/Mirobot-Photo-Sketch/actions/workflows/ci.yml/badge.svg)](https://github.com/yoobinkim541/Mirobot-Photo-Sketch/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/yoobinkim541/Mirobot-Photo-Sketch)](https://github.com/yoobinkim541/Mirobot-Photo-Sketch/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

照着图画临摹时，最难、最费时的是第一步——起草稿。这个开源项目**让机械臂代替人画出草稿**。输入照片或图画后，OpenCV 会生成线条路径，再由 [WLKATA Mirobot](https://www.wlkata.com/) 机械臂用 0.5 mm 自动铅笔在贴于墙面的 A4 纸上轻轻画出。即使没有机器人，也可以使用线条提取、3D 仿真和虚拟仿真。

<img src="assets/readme/processing-flow.jpg" width="820" alt="照片变成轮廓线和纸上的笔画路径，再由机械臂画出的过程">

系统流程示意图。从照片中提取线条，生成纸上的笔画路径，并检查可达范围和关节限位。实体机械臂通过 USB 串口控制，可选的 RViz 用 3D 方式显示动作。

> **应用界面目前只有韩文**，因此截图中的界面也是韩文。设计与技术选型见 [docs/ARCHITECTURE.en.md](docs/ARCHITECTURE.en.md)（英文）。部分更深入的资料（`LOG/` 中的工作记录、OpenCV 学习笔记）只有韩文。

## 目录

- [视频](#视频)
- [为什么做这个项目](#为什么做这个项目)
- [主要功能](#主要功能)
- [安装](#安装)
- [使用方法](#使用方法)
- [智能体面板](#智能体面板通过对话编辑)
- [3D 仿真](#3d-仿真无需机器人即可检查)
- [不同图像类型的处理过程与结果](#不同图像类型的处理过程与结果)
- [实物绘画：减少笔画末端的竖向痕迹](#实物绘画减少笔画末端的竖向痕迹)
- [局限与下一步](#局限与下一步)
- [技术栈与设计文档](#技术栈与设计文档)
- [开发报告](#开发报告)
- [向上游贡献](#向上游贡献)
- [开发](#开发)：测试、发布、目录、环境说明
- [许可证](#许可证)

## 视频

### 实物演示 (2:08)

WLKATA Mirobot 用 0.5 mm 自动铅笔画草稿的实拍（1.5 倍速），以及逐步减少笔画末端竖向痕迹的实物照片。旁白和字幕为韩文。

https://github.com/user-attachments/assets/5a8c62d1-4544-4af9-aa52-beab30442bdd

### 应用演示 (4:33)

真实应用界面的录屏，按以下顺序展示。旁白和字幕为韩文。

1. 打开照片，查看 12 个处理阶段。
2. 比较写实照片、彩色插画和黑白漫画的结果。
3. 调整参数，加入明暗排线，再排布到纸上。
4. 在智能体面板中通过对话编辑。
5. 运行关节仿真，并用网络摄像头确认纸张位置。
6. 不连接机器人进行虚拟绘画，绘画过程中用摄像头检查线条。

https://github.com/user-attachments/assets/d86eb715-7366-45a1-9d15-5b5d03f53f15

原始文件可在 [Releases 的 media-v1](https://github.com/yoobinkim541/Mirobot-Photo-Sketch/releases/tag/media-v1) 下载。旁白由本地运行的 Qwen3-TTS 生成。

## 为什么做这个项目

照着图画或照片临摹，通常要经过三个步骤。

| 步骤 | 做什么 | 在本项目中 |
|---|---|---|
| 1. 草稿 | 把握形状和比例，画出底稿 | **由机械臂代画** |
| 2. 勾线 | 在底稿上重新画出干净的线条 | 人 |
| 3. 上色 | 在线条内填色 | 人 |

不擅长画画的人最容易卡在第一步。眼睛、鼻子、嘴的位置，脸和身体的比例，头部的倾斜角度，没有练习很难画准。画错了就得擦掉重画，所以这一步也最耗时。而勾线和上色只要有底稿，沿着线条走就行。因此本项目只负责第一步。

- **一张照片生成草稿：** 写实照片、彩色插画、黑白漫画各自经过合适的处理流程转换为线条路径（[不同图像类型的处理过程与结果](#不同图像类型的处理过程与结果)），再由机械臂画在 A4 纸上。
- **轻轻地画：** 草稿只是底稿，线条不需要画得很深。这样在上面用笔勾线、上色后，底稿不会透出来。为减少笔画末端的竖向痕迹而让笔少压 1 mm，也是出于同样的考虑（[实物绘画](#实物绘画减少笔画末端的竖向痕迹)）。
- **由人来修整底稿：** 每个阶段都可以边看结果边调整参数，也可以通过对话删除或保留笔画，得到满意的底稿后再开始画。机器人动作之前，由人确认纸张和周围环境。

<img src="assets/readme/sketch-workflow.jpg" width="820" alt="机械臂照着照片轻轻画出草稿，人再勾线和上色的流程">

工作流程示意图。机械臂画出浅浅的底稿，人再勾线和上色。

## 主要功能

- **照片 → 线条路径：** 针对写实照片、彩色插画、黑白漫画的推荐设置；基于人脸检测的构图和面部细化；背景去除（可选）；明暗排线（可选）
- **分阶段视图：** 在阶段条中修改参数后，从改动的阶段开始重新计算
- **用机器人绘画：** 预检查 → 连接与回零 → 确认起始位置 → 人工最终确认 → 绘画 → 结束的安全流程，以及无需机器人的虚拟仿真
- **3D 仿真：** 关节限位检查；绘画时可在 RViz 中显示机器人进度（可选）
- **智能体：** 通过对话修改设置、提出笔画编辑建议（没有能让机器人动作的工具）

示例图像为 NASA 公有领域照片、Wikipe-tan 插画（CC BY-SA 3.0）和 1902 年的漫画（公有领域）（[出处](THIRD_PARTY_NOTICES.md)）。

## 安装

应用运行于 64 位 Windows 10/11。实际绘画需要 WLKATA Mirobot、USB（CH340）数据线、A4 纸和笔。没有机器人也可以使用线条提取、关节检查和虚拟绘画。

| 安装方式 | 开始使用 |
|---|---|
| 安装程序（.exe，推荐） | 从 [Releases](https://github.com/yoobinkim541/Mirobot-Photo-Sketch/releases) 下载并运行 `MirobotSketch-Setup-X.Y.Z.exe`。无需另外安装 Python。 |
| ZIP | 解压同一发布中的 `MirobotSketch-vX.Y.Z-windows-x64.zip`，图形界面运行 `MirobotSketch.exe`，命令行运行 `mirobot.exe`。 |
| 开发者安装 | 在 Python 3.10 及以上环境中克隆仓库，然后运行下面的命令。 |
| RViz 3D（可选） | 需要 Windows 11 + WSL2 或 Ubuntu 22.04。在应用中打开 **高级 → 安装/检查 RViz 3D 环境**（**고급 → RViz 3D 환경 설치·확인…**）。 |

```bash
git clone https://github.com/yoobinkim541/Mirobot-Photo-Sketch.git
cd Mirobot-Photo-Sketch
pip install -e .
```

背景去除、线稿、人脸关键点和文字检测模型会在首次使用时下载（背景去除模型最大，约 170 MB）。配置文件位置、附加软件包、SmartScreen 警告和 RViz 手动安装见[安装详细步骤](docs/USAGE.en.md#installation)（英文）。

## 使用方法

在 Windows 中打开 **Mirobot Sketch**。开发环境中可运行 `mirobot-sketch` 或 `python CV/gui_sketch.py`。下面的截图使用公开的示例插画（[示例出处](THIRD_PARTY_NOTICES.md)）。

### 1. 打开照片

点击首屏中央的 **打开图像**（**이미지 열기**），选择要处理的文件。

![首屏中央和左侧的打开图像按钮](assets/screenshots/usage-01-open.png)

### 2. 选择类型和细节程度

在左侧 **01 照片与推荐设置**（**01 사진과 추천 설정**）中，从 **写实照片**、**彩色插画**、**黑白漫画** 中选择一种，再从 **低**、**中**、**高** 中选择细节程度。应用会套用相应的推荐设置。

![左侧照片与推荐设置中选择了彩色插画和中等细节的界面](assets/screenshots/usage-02-preset.png)

### 3. 边看各阶段边调整

在阶段条中选择 **线条检测**（**선 검출**）等阶段后，大预览和左侧调节栏会切换到该阶段。修改参数后，从该阶段开始重新计算。若要加入明暗，在 **明暗排线**（**명암 빗금**）阶段提高明暗级别。

![线条检测阶段的大预览和左侧线条检测设置](assets/screenshots/usage-03-stage.png)

<details>
<summary>明暗排线设为 2 级的界面</summary>

![明暗排线设为 2 级的结果和左侧调节栏](assets/screenshots/usage-03-tone.png)

</details>

### 4. 确认纸面排布和时间

在 **顺序·纸张**（**순서·종이**）中确认 A4 纸上的排布、尺寸、笔画数和预计时间。点击 **仿真验证**（**시뮬레이션 검증**）可查看关节限位检查结果。下图保留了第 3 步中修改的线条检测参数，因此数字与使用推荐设置得到的[不同图像类型的结果](#不同图像类型的处理过程与结果)（151 笔，24.4 分钟）略有不同。

![A4 排布预览，以及笔画数、尺寸、预计时间和关节仿真结果卡片](assets/screenshots/usage-04-paper.png)

### 5. 用机器人绘画

在 **用机器人绘画**（**로봇으로 그리기**）窗口中选择连接方式（机器人或虚拟仿真），点击 **开始连接**（**연결 시작**）后，按预检查 → 连接与回零 → 确认起始位置 → 最终确认的顺序进行。实物绘画时，勾选确认笔尖已接触纸张中央且周围无障碍物的复选框，然后点击 **开始**（**시작**）。选择虚拟仿真，可以在没有机器人的情况下演练同一流程。

连接网络摄像头后，窗口右侧会把计划的图形和笔的可达范围叠加在真实纸张上，用来确认纸张位置是否正确。实物绘画过程中，每 8 秒检测一次已画完的笔画是否留下了线条，看得见的笔画标为绿色，看不见的标为红色（虚拟仿真中不检测）。

<p><img src="assets/screenshots/usage-05-draw.png" width="760" alt="用机器人绘画窗口中的连接方式和安全流程"></p>

<details>
<summary>虚拟仿真进行中的界面</summary>

![显示虚拟仿真进度和剩余时间的界面](assets/screenshots/usage-05-virtual.png)

</details>

摄像头、纸张位置对齐、自动校正、笔的设置、命令行和 SVG 见[使用方法详细说明](docs/USAGE.en.md#usage)（英文）。

## 智能体面板（通过对话编辑）

<p align="center"><img src="assets/screenshots/ui-agent.png" width="640" alt="打开智能体面板的界面"></p>

点击 GUI 右上角的 **✦ 智能体**（**✦ 에이전트**）按钮即可打开聊天面板。输入"笔画太多了，让它 15 分钟内画完""去掉背景杂点""把头发轮廓保留得更多些"之类的话，智能体会亲自查看原图和各阶段结果，然后修改设置或**提出**编辑建议。建议会在编辑阶段用红色、绿色和编号标出，可以像"除了 5 号都应用"这样按编号下指令。修改内容会立即反映到左侧设置和预览中。

| 连接方式 | 准备 |
|---|---|
| **Claude Code** | 安装 Claude Code 并用 `claude` 登录。应用会运行 `claude -p`，并把应用工具作为 MCP 服务器连接。 |
| **Codex** | 安装 Codex CLI 并登录。应用会运行 `codex exec`。 |
| **OpenRouter** | 在面板的 ⚙ 设置中输入 API 密钥（保存在 Windows 凭据管理器中）。默认模型为 `anthropic/claude-opus-5`，也可以选择其他支持工具调用和图像的模型。 |

智能体使用的工具如下。

- **查看：** 状态、图像（原图 / 各阶段结果 / 编辑 / 纸张）、笔画列表、点坐标
- **比较（`compare`）：** 原图 | 绘图 | 差异图，以及明暗相似度、轮廓还原度指标
- **修改：** 修改设置，提出编辑建议（删除、保留、移动点、删除点、插入点、平滑、剪切、连接、画短线），应用或取消建议，撤销，仿真
- **机器人准备检查（`robot_guide`，只读）：** 检查图形是否在笔的可达范围内、仿真是否通过、是否有纸张校准，并告诉人在"用机器人绘画"窗口中要做的步骤。

**没有能让机器人移动、连接或开始绘画的工具。** 实际绘画由用户在应用的"用机器人绘画"窗口中亲自确认后开始。交给命令行执行器时，需要导出 JSON 后输入 `yes`。绘画过程中，智能体只能读取，不能修改设置和编辑。

在开发环境中使用智能体，需要用 `pip install -e ".[agent]"` 安装所需软件包（mcp、keyring、requests）。

## 3D 仿真（无需机器人即可检查）

沿着与执行器相同的路径求解 Mirobot 逆运动学（IK），检查是否超出关节软限位（soft limit）。

```bash
mirobot-sim out/photo.json --plot out/joints.png --gif out/sim.gif
mirobot-sim --reach-map out/reach_map.png
```

如果装有 RViz 3D 环境，可在 GUI 的 **高级 → 用 RViz 3D 查看**（**고급 → RViz 3D로 보기**）中观看机械臂模型回放轨迹；绘画过程中，模型会跟随机器人的指令应答移动。安装方法见 [RViz 安装步骤](docs/USAGE.en.md#rviz-3d-environment-optional-wsl2--ros-2-humble--mirobot-model)（英文）。

### 为什么是 Ubuntu 22.04 + ROS 2 Humble

这一组合用于 RViz 3D 环境，**控制机器人并不需要它**。实物控制在 Windows 上直接通过 USB 串口发送 G-code。

- **ROS 2 Humble 是面向 Ubuntu 22.04（jammy）的 LTS 发行版**，在 22.04 上可直接用二进制包安装。安装脚本也会拒绝非 jammy 的系统。
- 3D 显示只需要 `ros-base` + `rviz2` + `robot_state_publisher` + 一个 WLKATA 模型包，比完整桌面版安装小得多。
- WLKATA 官方 ROS 2 仓库固定在提交 `c0a7ad4`，并确认可在这一组合下构建。其他组合（例如 Ubuntu 24.04 + Jazzy）未经验证。
- 同一脚本在 GitHub Actions 的 `ubuntu:22.04` 容器中运行，生成可导入 WSL 的镜像并上传到发布页。

详细理由以及 Windows ↔ WSL 的连接方式见[设计文档](docs/ARCHITECTURE.en.md#6-why-ubuntu-2204--ros-2-humble)（英文）。

## 不同图像类型的处理过程与结果

在左侧 **01 照片与推荐设置**（命令行用 `--type`）中选择图像类型后，各阶段的设置会随之改变。写实照片中没有画好的线条，所以要新生成线条；插画和漫画则沿着已经画好的线条走。

下图是三张示例图像各自用推荐设置直接运行的结果。只选取了对该类型影响较大的阶段，图下方的数字是应用阶段条中显示的摘要。绘图尺寸为长边 100 mm。图片和数字由 v0.5.2 在 Linux 上通过 `assets/make_pipeline_figures.py` 生成；写实照片的笔画数可能因操作系统不同而略有差异。

| | 写实照片（`photo`） | 彩色插画（`illustration`） | 黑白漫画（`manga`） |
|---|---|---|---|
| 背景 | 用 U²-Net 去除 | 保留 | 保留 |
| 预处理 | 模糊 5 px | 模糊 5 px | 用 11 px 中值滤波去除网点，再模糊 5 px |
| 生成线条 | 线稿模型先把照片转成线稿，再沿线稿描线 | 亮度边缘（Canny） | 亮度边缘（Canny） |
| 人脸 | 以原始分辨率再描一次面部，并用人脸关键点重画眼睛、眉毛和嘴 | 人脸检测（YuNet）针对真人面孔，在此示例中未检测到 | 同左 |
| 其他 | 杂线清理（删除 198 条），头发纹理线（10 笔） | 杂线清理只在使用线稿模型时运行，因此关闭 | 同左 |
| 结果 | 183 笔 · 56×100 mm · 预计 27.5 分钟 | 151 笔 · 100×93 mm · 预计 24.4 分钟 | 321 笔 · 100×99 mm · 预计 48.7 分钟 |

### 写实照片

<img src="assets/pipeline/photo.jpg" alt="写实照片处理过程：原图、线稿模型提取的线条、面部细化、杂线清理、平滑与简化、纸面排布">

如果直接描出照片的亮度边缘，皮肤纹理和阴影也会变成线条。所以先去除背景，再用线稿模型（Informative Drawings）把照片转成线稿，沿着这些线条作画（③）。检测到人脸时，会以原始分辨率再描一次面部（⑦）。杂线清理（⑧）会删除皮肤上的皱纹和短而淡的杂线，保留眼、鼻、嘴和轮廓。若是正脸，这一阶段还会用 478 个人脸关键点重画眼睛、眉毛和闭合的嘴。这张照片删除了 198 条，剩下 246 笔，再把相近的笔画连起来画，最终为 183 笔。

### 彩色插画

<img src="assets/pipeline/illustration.jpg" alt="彩色插画处理过程：原图、灰度预处理、线条检测、骨架与笔画、平滑与简化、纸面排布">

插画的轮廓线本来就很清晰，不需要背景去除和线稿模型。先转成灰度并稍加模糊（②），再寻找亮度边缘（③）。把边缘细化为一像素宽的骨架并转成笔画（④，610 笔），合并间距小于笔宽的双线、连接断线并平滑后为 180 笔，再把相近的笔画连起来画则为 151 笔。如果两块颜色不同的区域亮度相近、边缘检测不出来，可以把线条检测方式改为"색 차이"（颜色差异）。

### 黑白漫画

<img src="assets/pipeline/manga.jpg" alt="黑白漫画处理过程：原图、用中值滤波去除网点的预处理、线条检测、骨架与笔画、平滑与简化、纸面排布">

印刷漫画中的网点和杂点如果保留，每个点都会变成一条短笔画。所以在找线条之前，先用中值滤波（以 800 px 为基准取 11 px）去除细小纹理（②）。之后的处理与插画相同。分格框线和文字也是线条，会一起画出来；不想要的话，可以让智能体在编辑阶段删除。这个示例是 1902 年的印刷品，杂点较多，因此在三种类型中笔画最多（321 笔）。

## 实物绘画：减少笔画末端的竖向痕迹

### 实物中遇到的问题与校正

<img src="assets/readme/physical-setup.jpg" width="760" alt="自动铅笔夹具与绿柄螺丝刀配重、贴在薄背板上的 A4 纸、对着纸面的网络摄像头和通过 USB 连接的笔记本电脑">

硬件示意图。绿柄螺丝刀是为减少自动铅笔抖动而加上的配重。

| 问题 | 在实物上尝试的方法 |
|---|---|
| 夹在夹具中的自动铅笔笔尖会抖动，线条留下晃动。 | 用胶带把绿柄螺丝刀固定在自动铅笔上方，增加重量。 |
| 机械臂没有测量深度和压力的手段，在坚硬的墙面上画不出像样的线。 | 在纸后垫一块受压时会柔和凹陷的薄板。 |
| 压得太深会顶到背板，抬笔时留下竖向痕迹。纸面高低也不一致。 | 用 WLKATA Studio 调整起始姿态和笔尖接触纸面的初始位置。画出横竖测试线后，程序用罗技 BRIO 拍下结果，智能体看着照片反复调整路径和细节参数。 |

[十字测试](LOG/2026-11-12-j6-direction.md) · [纸面倾斜与平面校正](LOG/2026-11-12-j6-direction.md) · [竖向痕迹自动校正](LOG/2026-11-18-land-from-above.md) · [下压深度测试](LOG/2026-11-19-depth-ladder.md)（韩文）

### 笔画末端对比

笔每次接触和离开纸面时，笔画末端都会留下 2~3 mm 的竖向痕迹。起初整幅画因为这些痕迹看起来像梳齿。下面是用手机拍摄的机器人画作。五张照片都做了同样的处理：抹平光照不均，并按同一标准提高对比度。为了便于判断与原图的相似程度，也附上了原图的小缩略图（[出处](#实物绘画原图出处)）。

<table>
<tr>
<td align="center"><img src="assets/real-drawings/sources/stage-original.jpg" alt="①~③和 11-19 使用的原图：在舞台上唱歌的人物照片" width="120"><br>①~③·11-19 原图</td>
<td align="center"><img src="assets/real-drawings/sources/portrait-original.jpg" alt="④使用的原图：手持玫瑰的人物照片" width="120"><br>④ 原图</td>
</tr>
<tr>
<td><img src="assets/real-drawings/2026-11-16-before.jpg" alt="11-16 实物画作：头发、衣服和眼睛下方布满竖向痕迹" width="400"></td>
<td><img src="assets/real-drawings/2026-11-18-1553.jpg" alt="11-18 15:53 实物画作：加大了斜向抬笔，但仍留下许多竖向痕迹" width="400"></td>
</tr>
<tr>
<td align="center">① 11-16 22:41 · 489 笔</td>
<td align="center">② 11-18 15:53 · 488 笔（与①同一原图）</td>
</tr>
<tr>
<td><img src="assets/real-drawings/2026-11-18-2044.jpg" alt="11-18 20:44 实物画作：只有终点痕迹略有减少" width="400"></td>
<td><img src="assets/real-drawings/2026-11-19-lighter.jpg" alt="11-19 实物画作：把③的笔画少压 1 mm 画出，竖向痕迹大幅减少，线条变淡" width="400"></td>
</tr>
<tr>
<td align="center">③ 11-18 20:44 · 424 笔（与①同一原图）</td>
<td align="center">11-19 15:14 · 424 笔（与③同一原图和笔画，少压 1 mm）</td>
</tr>
<tr>
<td><img src="assets/real-drawings/2026-11-24-after.jpg" alt="11-24 实物画作：少压 1 mm 后几乎看不到竖向痕迹" width="400"></td>
<td></td>
</tr>
<tr>
<td align="center">④ 11-24 20:44 · 372 笔（不同原图）</td>
<td></td>
</tr>
</table>

| 画作 | 抬笔时斜向抬起（`edge_rise_mm`） | 落笔时（`edge_land_mm`） | 下压（`down_extra_mm`） | 结果 |
|---|---|---|---|---|
| ① 11-16 22:41 | 1.0 | 0 | −0.4 | 整幅画布满向下拖长的竖向痕迹。眼睛像梳子一样，横线下面挂着竖线。 |
| ② 11-18 15:53 | 1.5 | −2 → −1.0（绘画中自动调节，从第 121 笔起为 −1.0） | −0.4 | 超过 1.8 mm 的痕迹在起点占 25%，在终点占 24%（摄像头测量，以看得见线条的 485 笔为准）。 |
| ③ 11-18 20:44 | 1.5 → 1.75（从第 51 笔起） | −2 → −0.75（从第 204 笔起固定） | −0.4 | 只有终点痕迹降到 18%，起点仍为 24%（以看得见线条的 398 笔为准）。从照片上看也和②差别不大。 |
| 11-19 15:14（与③同一原图和笔画） | 1.75 | −0.75 | **−1.4** | 与③相比，起点痕迹从 96 处减到 52 处，终点痕迹从 71 处减到 44 处（在计划的 424 笔中分别为 23% → 12%、17% → 10%）。用户也在纸上亲自确认过。 |
| ④ 11-24 20:44 | 0.75 → 1.25 → 1.75（绘画中自动调节） | −1.25 | −1.4 | 从手机照片看，头发、脸和衣服上几乎看不到拖长的痕迹（无摄像头数据）。由于原图不同，没有做数值比较。 |

- **无效的方法：** 斜向抬笔、从上方落笔，起点痕迹都没有变化（②→③）。用测试纸测量后发现，落笔速度（50~400 mm/min）与痕迹长度也无关。
- **有效的方法：** 让整条线少压 1 mm（`down_extra_mm` −0.4 → −1.4）。推测原因是下压力使笔尖被向上顶起，抬笔时又落回原处，从而留下痕迹（推测）。
- **代价：** 压得轻，线条就会变淡。应用的线条检查中"看不见的笔画"从 23 笔增加到 44 笔，但用户直接看纸时发现线条只是变淡，并没有缺线。推测是摄像头不太容易拍到淡线（推测）。作为底稿，这个方向是对的。

详细测量见 [LOG/2026-11-16](LOG/2026-11-16-end-ticks-edge-rise.md)、[11-18](LOG/2026-11-18-land-from-above.md)、[11-19](LOG/2026-11-19-depth-ladder.md)（韩文）。

### 教授肖像实物画

<table>
<tr>
<td align="center"><img src="assets/real-drawings/sources/professor-original.jpg" alt="教授肖像原图" width="200"><br>原图</td>
<td align="center"><img src="assets/real-drawings/2026-11-19-professor.jpg" alt="教授肖像实物画：用淡淡的铅笔线画出眼镜、嘴和衣领轮廓" width="400"><br>11-19 16:38 · 109 笔 · 14.5 分钟（少压 1 mm 的设置）</td>
</tr>
</table>

用少压 1 mm 的设置画成。应用的线条检查把 109 笔中的 24 笔计为"看不见"，但纸上并没有缺线。

### 动画场景实物画

<table>
<tr>
<td align="center"><img src="assets/real-drawings/sources/anime-original.jpg" alt="动画场景原图" width="200"><br>原图</td>
<td align="center"><img src="assets/real-drawings/anime-result.jpg" alt="用铅笔在纸上画出的动画场景实物草稿" width="400"><br>实物画</td>
</tr>
</table>

与画同一场景的两条运行记录比较线条形状，看起来是 9 月 30 日的那次运行（205 笔，推测）。[9 月 30 日运行](LOG/runs/run-20260930-211640.json) · [11 月 3 日运行](LOG/runs/run-20261103-194436.json)

#### 实物绘画原图出处

原图缩略图仅为比较机器人画作与原图的相似程度而以小尺寸（长边 200 px）引用。版权归各权利人所有，权利人提出要求即删除。

- ①~③·11-19：网上公开的歌手 IU 舞台照片（原摄影者不详）。
- ④：网上公开的歌手 IU 照片（原摄影者不详）。
- 教授肖像：Robot Newspaper（로봇신문）报道 ["'젊은 로봇 공학자' (27) ETRI 최성록 박사"](http://www.irobotnews.com/news/articleView.html?idxno=17997)（2019-08-18）中的照片。
- 动画：《SPY×FAMILY》场景（© 遠藤達哉/集英社・SPY×FAMILY製作委員会）。

## 局限与下一步

- **线条清晰度：** 少压 1 mm 后竖向痕迹减少了，但线条变淡。如何在减少痕迹的同时让淡线也清晰可见，仍是待解决的课题。
- **写实表现：** 可以进一步尝试能体现照片明暗和质感的线条布局与排线表现。
- **在仿真中学习：** 目前用逆运动学（IK）和 G-code 发送路径。下一步考虑在 Isaac Sim 数字孪生中对背板形变和自动铅笔接触建模，用 Isaac Lab 的强化学习、模仿学习掌握动作，再迁移到实物上（sim-to-real）。这样可以学习接触条件变化的情况，但需要让仿真与实物一致，并重新验证学到的动作。[Isaac Lab 文档](https://docs.nvidia.com/isaaclab/isaac-lab)
- **与 ROS 2 MoveIt 2 的比较：** MoveIt 2 可以在检查关节约束和碰撞的同时规划路径。不过需要与现有的 USB 串口执行器对接，而要适应笔的压力，还得另外实现接触控制或学习。[MoveIt 文档](https://moveit.ai/documentation/concepts/)

## 技术栈与设计文档

| 领域 | 使用的技术 |
|---|---|
| 图像处理 | [OpenCV](https://opencv.org/)（Canny、中值滤波、形态学、`approxPolyDP`、YuNet 人脸检测）、[scikit-image](https://scikit-image.org/)（`skeletonize`）、[NumPy](https://numpy.org/)、[SciPy](https://scipy.org/) |
| 背景去除 | [U²-Net](https://github.com/xuebinqin/U-2-Net)（[ONNX Runtime](https://onnxruntime.ai/)） |
| UI | [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) |
| 机器人通信 | [pyserial](https://github.com/pyserial/pyserial) — USB 串口 G-code |
| 3D 可视化 | [ROS 2 Humble](https://docs.ros.org/en/humble/) + [RViz](https://github.com/ros2/rviz) + WLKATA 官方 URDF（WSL2 Ubuntu 22.04） |
| 智能体 | [MCP](https://modelcontextprotocol.io/)、Claude Code / Codex CLI / OpenRouter |
| 打包与发布 | [PyInstaller](https://pyinstaller.org/)、[Inno Setup](https://jrsoftware.org/isinfo.php)、GitHub Actions |

每个阶段选择了什么、为什么这样选，用到的 OpenCV 函数，Windows ↔ WSL2 桥接设计以及打包方式，见 **[docs/ARCHITECTURE.en.md](docs/ARCHITECTURE.en.md)**（英文）。

## 开发报告

这份报告（韩文）按时间顺序整理了 2026 年 9 月 24 日至 11 月 26 日的实现和实物测试，并记录了每一步为什么这样做、得到了什么、失去了什么。内容包括：从灰度、边缘、中心线方法出发，为写实照片增加处理层的过程；自动铅笔、背板、摄像头校正等实物问题；以及局限与下一步（线条清晰度、写实表现、Isaac Sim 学习、MoveIt 2）。

| 版本 | 篇幅 | 文件 |
|---|---|---|
| 简要版 | 15 页，图 11 张、表 2 张 | [PDF](docs/reports/Mirobot_Sketch_report_brief.pdf) · [DOCX](docs/reports/Mirobot_Sketch_report_brief.docx) |
| 详细版 | 25 页，图 14 张、表 5 张，含目录 | [PDF](docs/reports/Mirobot_Sketch_report_full.pdf) · [DOCX](docs/reports/Mirobot_Sketch_report_full.docx) |

主要结果：

- **横向放大 1.37 倍：** 通过十字测试、空中测试和逐个关节测试，发现 J6 电机的旋转方向与固件模型相反。修改控制器设置（`$3`、`$23`）后，计划为 90 mm 的横向间距从 123.2 mm 恢复到 89.0 mm。
- **纸面倾斜与随高度变化的缩放：** 用深度阶梯拟合纸面（左下与右上相差约 6 mm），再用基于 20 个实测点的二次式预先扭曲绘图坐标，把行距误差从 9 mm 减小到 1.2 mm 以内。
- **笔画末端的竖向痕迹：** 通过四张测试纸（斜向抬笔、从上方落笔、落笔速度、下压深度）确认：落笔速度无关，下压深度和抬笔方向才是关键。同一幅画保持斜向抬笔参数不变、只少压 1 mm，竖向痕迹明显减少（按摄像头测量，起点痕迹 23% → 12%）。斜向抬笔只对终点痕迹有效。
- **自动校正的条件：** 根据 10~24 个端点做出的判断在不同画作之间结果相反，因此加入了至少 30 个端点、符号检验、固定中间值等条件。

报告中为了比较实物画作，收录了人物照片以及据此画出的画。

## 向上游贡献

本项目使用 [WLKATA 官方 ROS 2 仓库](https://github.com/wlkata/Wlkata_Mirobot_Ros2)中的 URDF 和网格。但这个仓库在全新克隆后构建会失败。我们找出原因并修复，向上游提交了 PR，每个 PR 中都附有在 `ros:humble` 容器中对比修改前后的结果。

| PR | 问题 | 修改 |
|---|---|---|
| [#2](https://github.com/wlkata/Wlkata_Mirobot_Ros2/pull/2) | `wlkata_mirobot_description` 试图安装仓库中不存在的 `textures/` 目录，导致构建失败（即 [issue #1](https://github.com/wlkata/Wlkata_Mirobot_Ros2/issues/1) 中的错误）。 | 删除了未使用的安装规则（网格全部为 STL）。 |
| [#3](https://github.com/wlkata/Wlkata_Mirobot_Ros2/pull/3) | `wlkata_mirobot_moveit_config` 试图安装仓库中不存在的 `.setup_assistant`，导致构建失败。缺少这个文件，也无法用 MoveIt Setup Assistant 重新打开该包。 | 按照包内的 URDF、SRDF 和 ros2_control 配置添加了 `.setup_assistant`。 |
| [#4](https://github.com/wlkata/Wlkata_Mirobot_Ros2/pull/4) | `wlkatapython.py` 不在源码中，只存在于提交进仓库的 `build/` 里。因此 `pip install .` 安装的是旧的构建文件，而不是当前源码。 | 添加了模块文件，删除了 `build/`、`egg-info`、`.pyc`，并添加了 `.gitignore`。 |

在这些 PR 合并之前，本项目的安装脚本（[`packaging/wsl/setup_ros_env.sh`](packaging/wsl/setup_ros_env.sh)）固定使用提交 `c0a7ad4`，并先创建空的 `textures/` 目录再构建。本项目只构建 `wlkata_mirobot_description`，因此不受 PR #3、#4 所涉及问题的影响。

## 开发

### 测试

```bash
python -m unittest discover -s tests -v
```

### 发布（CI/CD）

- **CI**（`.github/workflows/ci.yml`）：每次向 main 推送和每个 PR，都会在 Windows/Ubuntu × Python 3.11/3.13 上检查测试和命令行工具。
- **CD**（`.github/workflows/release.yml`）：推送 `v*` 标签后构建 Windows .exe，用构建出的 exe 检查运行情况，再以 zip 和安装程序的形式上传到 GitHub Releases。同一发布中还会上传 RViz 3D 环境镜像。该镜像是在 `ubuntu:22.04` 容器中用安装脚本生成、并确认过 ROS 和模型的 WSL 根文件，同时附带 SHA256。
- **Dependabot**（`.github/dependabot.yml`）：每周以 PR 的形式提示 Actions 和依赖项的更新。

发布新版本时，先提高 `mirobot_sketch/__init__.py` 中的 `__version__`，再推送标签。

```bash
git tag -a vX.Y.Z -m "..." && git push origin vX.Y.Z
```

### 目录

| 路径 | 内容 |
|---|---|
| `mirobot_sketch/` | Python 包：CV 流水线、纸面坐标、执行器、仿真器、GUI（`data/` 中有默认设置、图标和人脸模型） |
| `mirobot_sketch/agent/` | 智能体：工具定义、对话后端（OpenRouter / Claude Code / Codex）、MCP 服务器、本地桥接、聊天面板 |
| `CV/` | 仓库用入口文件（`gui_sketch.py`、`make_strokes.py`），`experiments/` 为学习阶段的脚本 |
| `robot/` | 机器人设置（`drawing_config.json`）、仓库用执行器入口、早期串口/夹爪/气泵测试代码 |
| `sim/` | 仓库用仿真器入口、RViz 回放（WSL2 ROS 2） |
| `packaging/` | PyInstaller 构建设置、安装程序（Inno Setup）、WSL ROS 环境安装脚本（`wsl/`） |
| `.github/workflows/` | CI（测试）、Release（推送标签时构建 .exe 和镜像） |
| `assets/` | 应用图标、README 截图和示例图片 |
| `trajectories/` | 图形模板和测试路径 |
| `docs/` | 设计文档（[ARCHITECTURE](docs/ARCHITECTURE.en.md)）、详细使用说明（[USAGE](docs/USAGE.en.md)）、开发报告（`docs/reports/`）、OpenCV 学习资料 |
| `LOG/` | 按日期的工作记录、运行记录（韩文） |
| `tests/` | 回归测试 |

### 环境说明

- 实物控制在 Windows 上通过 pyserial 进行。通过 USB 直通给 WSL2 的 CH340 端口读不到应答。
- 每次重新打开串口，控制板都会复位。运行期间不要让其他程序打开同一端口。
- ROS 2 Humble（WSL2）只用于 RViz 3D 显示，机器人控制不使用 ROS。

## 许可证

[MIT](LICENSE)。所用第三方模型和示例图像的出处与许可证见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

本项目始于开源编程（2026-2）课程的学期项目。
