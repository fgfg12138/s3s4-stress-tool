"""独立版一页式共享 UI。核心状态机继续由 s3_s4_reboot.py 提供。"""
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox, scrolledtext

import s3_s4_reboot as core


class StandaloneApp(core.UnifiedStressApp):
    def __init__(self, root, kind):
        if kind not in ("s3s4", "reboot"):
            raise ValueError(f"未知独立版类型: {kind}")
        self.standalone_kind = kind
        super().__init__(root)

    def _manual_start_hint(self):
        if self.standalone_kind == "reboot":
            return "程序已就绪，请设置重启目标次数并点击「开始测试」。"
        return "程序已就绪，请选择 S3/S4 模式及目标次数并点击「开始测试」。"

    def _visible_phases(self):
        if self.standalone_kind == "reboot":
            return [core.PHASE_REBOOT]
        return [core.PHASE_S3, core.PHASE_S4]

    def _detect_pwrtest(self):
        if self.standalone_kind == "reboot":
            self._pwrtest_path = None
            return
        path = core.find_pwrtest()
        self._pwrtest_path = path
        if path:
            self._pwrtest_status_var.set("✓ 已就绪")
            self.pwrtest_indicator.config(foreground="#16A34A")
        else:
            self._pwrtest_status_var.set("✗ 未找到 — 请将 pwrtest.exe 放入 tools/ 目录")
            self.pwrtest_indicator.config(foreground="#DC2626")

    def _detect_sleep_cap_async(self):
        if self.standalone_kind == "reboot":
            return
        super()._detect_sleep_cap_async()

    def _build_ui(self):
        title = "S3 / S4 压力测试" if self.standalone_kind == "s3s4" else "Reboot 压力测试"
        self.root.title(f"{title} {core.VERSION}")
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self._compact_ui = screen_w < 1000 or screen_h < 700
        if self._compact_ui:
            width = max(640, min(760, screen_w - 20))
            height = max(460, min(520, screen_h - 80))
        else:
            width, height = 960, 640
        self.root.geometry(f"{width}x{height}")
        self.root.minsize(640, 460)
        compact = width < 900 or height < 600
        self.mode_var.set("reboot" if self.standalone_kind == "reboot" else "s3")

        header = tk.Frame(self.root, bg=self.colors["navy"], height=44 if compact else 48)
        header.pack(side=tk.TOP, fill=tk.X)
        header.pack_propagate(False)
        tk.Label(header, text=title, bg=self.colors["navy"], fg="#FFFFFF",
                 font=("Microsoft YaHei UI", 13 if compact else 15, "bold")).pack(side=tk.LEFT, padx=12, pady=9)
        tk.Label(header, text=core.VERSION, bg="#1E3A8A", fg="#DBEAFE",
                 font=("Microsoft YaHei UI", 9, "bold"), padx=9, pady=4).pack(side=tk.RIGHT, padx=12)

        self._build_fixed_controls()

        # 顶部状态区
        status = ttk.Frame(self.root, style="Card.TFrame", padding=8)
        status.pack(side=tk.TOP, fill=tk.X, padx=10, pady=(8, 6))
        status_grid = ttk.Frame(status, style="Card.TFrame")
        status_grid.pack(fill=tk.X)
        for col in range(4):
            status_grid.columnconfigure(col, weight=1)
        for col, caption, attr, value, style in (
            (0, "当前状态", "status_label", "未开始", "StatusValue.TLabel"),
            (1, "完成进度", "progress_label", "0 / 0", "Progress.TLabel"),
            (2, "倒计时", "countdown_label", "—", "Countdown.TLabel"),
            (3, "异常计数", "fail_count_label", "失败: 0", "Failure.TLabel"),
        ):
            box = ttk.Frame(status_grid, style="Card.TFrame")
            box.grid(row=0, column=col, sticky=tk.W, padx=4)
            ttk.Label(box, text=caption, style="StatusCaption.TLabel").pack(anchor=tk.W)
            label = ttk.Label(box, text=value, style=style)
            label.pack(anchor=tk.W)
            setattr(self, attr, label)

        if self.standalone_kind == "s3s4":
            engine_row = ttk.Frame(status, style="Card.TFrame")
            engine_row.pack(fill=tk.X, pady=(4, 0))
            ttk.Label(engine_row, text="PwrTest", style="CardHint.TLabel").pack(side=tk.LEFT, padx=(0, 8))
            self.pwrtest_indicator = ttk.Label(engine_row, textvariable=self._pwrtest_status_var,
                                               style="CardHint.TLabel", foreground=self.colors["success"])
            self.pwrtest_indicator.pack(side=tk.LEFT)
            ttk.Label(engine_row, textvariable=self._sleep_cap_var,
                      style="CardHint.TLabel", foreground=self.colors["navy"]).pack(side=tk.LEFT, padx=(16, 0))
            ttk.Button(engine_row, text="重新检测", style="Link.TButton",
                       command=self._detect_pwrtest).pack(side=tk.RIGHT)
        else:
            # 保留隐藏指示器兼容基类属性引用
            self.pwrtest_indicator = ttk.Label(status, textvariable=self._pwrtest_status_var)

        # 双栏主区域
        main = ttk.Frame(self.root)
        main.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=(0, 8))
        main.columnconfigure(0, weight=1, uniform="standalone_columns")
        main.columnconfigure(1, weight=1, uniform="standalone_columns")
        main.rowconfigure(0, weight=1)
        left = ttk.Frame(main)
        right = ttk.Frame(main)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        right.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        hint_cfg = "目标次数与等待时间（0 = 无限循环）" if self.standalone_kind == "reboot" else "单选填 0 = 无限循环；串行填 0 = 跳过"
        config = self._card(left, "测试配置", hint_cfg)
        config.grid(row=0, column=0, sticky="ew", pady=(0, 7))
        if self.standalone_kind == "s3s4":
            self._build_s3_config(config)
        else:
            self._build_reboot_config(config)

        self.adv_frame = self._card(left, "高级选项", "设备快照与异常判定")
        self.adv_frame.grid(row=1, column=0, sticky="nsew")
        self._build_advanced(self.adv_frame)

        self._device_frame = self._card(right, "设备监控", "每行一个设备；同名多设备请用「导入设备」")
        self._device_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 7))
        self.device_text = scrolledtext.ScrolledText(
            self._device_frame, height=2 if compact else 5, wrap=tk.WORD,
            bg="#F8FAFC", fg=self.colors["text"], insertbackground=self.colors["text"],
            selectbackground="#BFDBFE", relief=tk.SOLID, borderwidth=1,
            highlightthickness=1, highlightbackground=self.colors["border"],
            font=("Consolas", 9 if compact else 10))
        self.device_text.pack(fill=tk.BOTH, expand=True, pady=(5, 5))
        device_buttons = ttk.Frame(self._device_frame, style="Card.TFrame")
        device_buttons.pack(fill=tk.X)
        self.import_btn = ttk.Button(device_buttons, text="导入设备", style="Secondary.TButton",
                                     command=self.import_devices)
        self.import_btn.pack(side=tk.LEFT, padx=(0, 4))
        self.save_btn = ttk.Button(device_buttons, text="保存列表", style="Secondary.TButton",
                                   command=self.on_save_devices)
        self.save_btn.pack(side=tk.LEFT, padx=4)
        self.load_btn = ttk.Button(device_buttons, text="加载列表", style="Secondary.TButton",
                                   command=self.on_load_devices)
        self.load_btn.pack(side=tk.LEFT, padx=4)

        log_card = self._card(right, "运行日志", "测试进度与异常日志")
        log_card.grid(row=1, column=0, sticky="nsew")
        self.txt_status = scrolledtext.ScrolledText(
            log_card, height=2 if compact else 5, wrap=tk.WORD, state=tk.DISABLED,
            bg=self.colors["navy"], fg="#CBD5E1", insertbackground="#FFFFFF",
            selectbackground="#1D4ED8", relief=tk.FLAT, borderwidth=0,
            font=("Consolas", 9 if compact else 10))
        self.txt_status.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        self.txt_status.tag_configure("error", foreground="#FCA5A5")
        self.on_mode_change()

    def _card(self, parent, title, hint=""):
        frame = ttk.Frame(parent, style="Card.TFrame", padding=8)
        ttk.Label(frame, text=title, style="CardTitle.TLabel").pack(anchor=tk.W)
        if hint:
            ttk.Label(frame, text=hint, style="CardHint.TLabel").pack(anchor=tk.W)
        return frame

    def _hidden_entry(self, default):
        entry = ttk.Entry(self.root)
        entry.insert(0, default)
        return entry

    def _build_s3_config(self, parent):
        mode_row = ttk.Frame(parent, style="Card.TFrame")
        mode_row.pack(fill=tk.X, pady=(4, 2))
        for text, value in (("仅 S3 睡眠", "s3"), ("仅 S4 休眠", "s4"), ("S3 → S4 串行", "s3s4")):
            ttk.Radiobutton(mode_row, text=text, variable=self.mode_var, value=value,
                            command=self.on_mode_change).pack(side=tk.LEFT, padx=(0, 10))
        target_row = ttk.Frame(parent, style="Card.TFrame")
        target_row.pack(fill=tk.X, pady=2)
        for label, attr in (("S3 目标", "target_s3_entry"), ("S4 目标", "target_s4_entry")):
            ttk.Label(target_row, text=label, style="CardHint.TLabel").pack(side=tk.LEFT, padx=(0, 4))
            entry = ttk.Entry(target_row, width=6, justify=tk.CENTER)
            entry.insert(0, "1000")
            entry.pack(side=tk.LEFT, padx=(0, 10))
            setattr(self, attr, entry)
        self.target_reboot_entry = self._hidden_entry("0")
        self.reboot_countdown_entry = self._hidden_entry("15")
        self.post_boot_wait_entry = self._hidden_entry("15")
        param_row = ttk.Frame(parent, style="Card.TFrame")
        param_row.pack(fill=tk.X, pady=(3, 0))
        for label, attr in (("进入前", "pre_wait_entry"), ("唤醒后", "post_wait_entry"),
                            ("定时", "timer_entry")):
            ttk.Label(param_row, text=label, style="CardHint.TLabel").pack(side=tk.LEFT, padx=(0, 3))
            entry = ttk.Entry(param_row, width=5, justify=tk.CENTER)
            entry.insert(0, str(core.MIN_PWRTEST_SLEEP_SECONDS) if attr == "timer_entry" else "15")
            entry.pack(side=tk.LEFT, padx=(0, 7))
            setattr(self, attr, entry)
        ttk.Label(param_row, text="秒", style="CardHint.TLabel").pack(side=tk.LEFT)

    def _build_reboot_config(self, parent):
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill=tk.X, pady=(6, 4))
        ttk.Label(row, text="Reboot 目标", style="CardHint.TLabel").pack(side=tk.LEFT, padx=(0, 5))
        self.target_reboot_entry = ttk.Entry(row, width=7, justify=tk.CENTER)
        self.target_reboot_entry.insert(0, "1000")
        self.target_reboot_entry.pack(side=tk.LEFT)
        ttk.Label(row, text="(0 = 无限循环)", style="CardHint.TLabel").pack(side=tk.LEFT, padx=(6, 0))
        self.target_s3_entry = self._hidden_entry("0")
        self.target_s4_entry = self._hidden_entry("0")

        timing = ttk.Frame(parent, style="Card.TFrame")
        timing.pack(fill=tk.X, pady=3)
        ttk.Label(timing, text="重启倒计时(秒)", style="CardHint.TLabel").pack(side=tk.LEFT, padx=(0, 4))
        self.reboot_countdown_entry = ttk.Entry(timing, width=6, justify=tk.CENTER)
        self.reboot_countdown_entry.insert(0, "15")
        self.reboot_countdown_entry.pack(side=tk.LEFT, padx=(0, 12))
        ttk.Label(timing, text="开机后等待(秒)", style="CardHint.TLabel").pack(side=tk.LEFT, padx=(0, 4))
        self.post_boot_wait_entry = ttk.Entry(timing, width=6, justify=tk.CENTER)
        self.post_boot_wait_entry.insert(0, "15")
        self.post_boot_wait_entry.pack(side=tk.LEFT)

        self.pre_wait_entry = self._hidden_entry("15")
        self.post_wait_entry = self._hidden_entry("15")
        self.timer_entry = self._hidden_entry(str(core.MIN_PWRTEST_SLEEP_SECONDS))

    def _build_advanced(self, parent):
        options = ttk.Frame(parent, style="Card.TFrame")
        options.pack(fill=tk.BOTH, expand=True, pady=(3, 0))
        self._adv_visible = True
        self._adv_inner = options
        for text, variable, row, column, colspan in (
            ("全设备快照对比", self.enable_snapshot, 0, 0, 1),
            ("丢失判失败", self.loss_as_fail, 0, 1, 1),
            ("忽略状态变化", self.ignore_status_change, 0, 2, 1),
            ("记录新增设备", self.log_new_device, 1, 0, 1),
            ("忽略黄感（日志仍记录）", self.ignore_yellow_var, 1, 1, 2),
        ):
            ttk.Checkbutton(options, text=text, variable=variable).grid(
                row=row, column=column, columnspan=colspan, sticky=tk.W, padx=2, pady=2)

    def _build_fixed_controls(self):
        controls = ttk.Frame(self.root, style="Card.TFrame", padding=7)
        controls.pack(side=tk.BOTTOM, fill=tk.X)
        row = ttk.Frame(controls, style="Card.TFrame")
        row.pack(fill=tk.X)
        self.start_btn = ttk.Button(row, text="开始测试", style="Primary.TButton", command=self.on_start)
        self.start_btn.pack(side=tk.LEFT, padx=(0, 5))

        if self.standalone_kind == "reboot":
            self.pause_btn = ttk.Button(row, text="暂停", style="Secondary.TButton",
                                        command=self.on_pause, state=tk.DISABLED)
            self.pause_btn.pack(side=tk.LEFT, padx=5)
            self.resume_btn = ttk.Button(row, text="继续", style="Secondary.TButton",
                                         command=self.on_resume, state=tk.DISABLED)
            self.resume_btn.pack(side=tk.LEFT, padx=5)
        else:
            # S3/S4 不支持暂停，隐藏按钮并保留引用兼容基类
            self.pause_btn = ttk.Button(self.root)
            self.resume_btn = ttk.Button(self.root)

        self.stop_btn = ttk.Button(row, text="停止测试", style="Danger.TButton",
                                   command=self.on_stop, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        if self.standalone_kind == "reboot":
            self.reset_btn = ttk.Button(row, text="重置状态", style="Secondary.TButton",
                                        command=self.on_reset_state)
            self.reset_btn.pack(side=tk.LEFT, padx=5)

        ttk.Button(row, text="日志目录", style="Secondary.TButton",
                   command=self.on_open_log_dir).pack(side=tk.RIGHT, padx=5)

        if self.standalone_kind == "reboot":
            startup_row = ttk.Frame(controls, style="Card.TFrame")
            startup_row.pack(fill=tk.X, pady=(4, 0))
            ttk.Label(startup_row, text="开机自启动（开始时自动配置，停止时自动清理）:",
                      style="CardHint.TLabel").pack(side=tk.LEFT)
            ttk.Label(startup_row, textvariable=self.startup_var, style="CardHint.TLabel").pack(side=tk.LEFT, padx=5)

    def on_reset_state(self):
        if self.test_running or self._stopping:
            messagebox.showwarning("测试运行中", "请先停止当前测试再重置状态。")
            return
        if not messagebox.askyesno("重置状态", "确定清除未完成的进度、错误标记和残留自启动吗？"):
            return
        self._stop_cancel_failed = False
        self._reboot_command_sent = False
        if core.reset_state(self.state):
            core.remove_from_startup()
            self.startup_var.set("已添加" if core.is_in_startup() else "未添加")
            self.progress_label.config(text="0 / 0")
            self.fail_count_label.config(text="失败: 0")
            self.status_label.config(text="未开始", foreground="black")
            self._log_status("已重置测试状态并清理自启动。")
        else:
            messagebox.showerror("重置失败", "无法写入状态文件，请检查目录权限。")

    def on_mode_change(self):
        state = tk.DISABLED if self.test_running else tk.NORMAL
        if self.standalone_kind == "reboot":
            self.target_reboot_entry.config(state=state)
            self.target_s3_entry.config(state=tk.DISABLED)
            self.target_s4_entry.config(state=tk.DISABLED)
            return
        mode = self.mode_var.get()
        self.target_s3_entry.config(state=state if mode in ("s3", "s3s4") else tk.DISABLED)
        self.target_s4_entry.config(state=state if mode in ("s4", "s3s4") else tk.DISABLED)
        self.target_reboot_entry.config(state=tk.DISABLED)

    def toggle_adv(self):
        """一页式布局始终展开高级选项，保留该方法兼容既有调用。"""
        self._adv_visible = True
