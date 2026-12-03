# s3s4-stress-tool

Windows **S3 睡眠 / S4 休眠** 独立循环压力测试工具（Python + Tkinter）。

## 主要功能

- **三种运行模式**：仅 S3 睡眠 / 仅 S4 休眠 / S3 → S4 串行（单选填 `0` 支持无限循环）。
- **本机睡眠能力提示**：启动后自动检测并显示当前系统的 S3 / S4 支持状态。
- **PwrTest 定时唤醒**：支持设置进入前等待、唤醒后恢复与定时唤醒秒数（≥ 30 秒）。
- **设备监控与同名多设备追踪**：
  - 全设备快照对比（检测丢失、新增、状态变化与异常黄感设备）。
  - 同名多设备按 `InstanceId`（附带硬盘 `SerialNumber`）展开绑定，汇总区按唯一标识累计统计异常次数。

## 准备依赖（PwrTest.exe）

因微软版权限制，本仓库**不包含 `pwrtest.exe` 和预编译 `.exe`**。

使用前请从微软官方 **Windows Driver Kit (WDK)** 获取 `PwrTest.exe` 并放到 `tools/pwrtest.exe`（或直接在本机安装 WDK，程序会自动搜索标准 WDK 路径）。

## 源码运行

```cmd
python s3s4_app.py
```

## 自行打包为单文件 .exe

先将 `pwrtest.exe` 放入 `tools/` 目录，再执行：

```cmd
pip install pyinstaller
pyinstaller --noconfirm s3s4_test_tool.spec
```
