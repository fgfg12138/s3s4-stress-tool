# s3s4-stress-tool

Windows 下单独测 **S3（睡眠）/ S4（休眠）** 循环唤醒的小工具，带界面，主要用来盯唤醒后有没有设备掉线、黄感或者状态异常。

## 用法说明

- 支持 **仅 S3**、**仅 S4** 和 **S3 -> S4 串行**。单选 S3 或 S4 时目标填 `0` 就是无限循环；选串行时 `0` 表示跳过对应阶段。
- 底层靠微软的 `PwrTest.exe` 定时唤醒，**定时唤醒至少填 30 秒**（低于 30 秒 PwrTest 会直接报错跳过睡眠）。
- 界面顶部会顺带显示当前系统支不支持 S3/S4（比如系统没开休眠时 S4 会提示不可用）。
- 如果机器里插了多块同型号硬盘，点 **导入设备** 可以把它们按 `InstanceId` 和硬盘序列号（SN）拆开选中，日志顶部会统计每块盘各出了几次异常，方便判断是不是同一块盘掉。

## 运行与打包

仓库里**不放 `pwrtest.exe` 和 `.exe` 成品**，用之前自己准备一下：

1. 从微软官方安装 **Windows Driver Kit (WDK)**（或从已装 WDK 的机器拷一份 `PwrTest.exe`）放到 `tools/pwrtest.exe`；本机如果已经装了 WDK，程序启动后会自己找。
2. 直接运行源码（需要管理员权限）：

```cmd
python s3s4_app.py
```

3. 想打包成单文件 `.exe` 发给测试机用：

```cmd
pip install pyinstaller
pyinstaller --noconfirm s3s4_test_tool.spec
```

运行日志和状态保存在程序同级的 `Logs/` 和 `s3s4_state.json`。
