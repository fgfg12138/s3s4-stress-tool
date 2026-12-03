"""S3/S4 独立版入口，共享混合版已验证核心。"""
import os
import sys
from pathlib import Path

RUNTIME_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
os.environ["STRESS_APP_NAME"] = "s3s4_test_tool"
os.environ["STRESS_APP_TITLE"] = "S3 / S4 压力测试"
os.environ["STRESS_APP_VERSION"] = "v2.0.0"
os.environ["STRESS_HOME_DIR"] = str(RUNTIME_DIR)
os.environ["STRESS_STATE_FILE"] = "s3s4_state.json"
os.environ["STRESS_DEVICE_LIST_FILE"] = "s3s4_device_list.txt"

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(RUNTIME_DIR))

import s3_s4_reboot as core
from standalone_base import StandaloneApp


def main():
    if not core.is_admin():
        core.run_as_admin()
        return
    root = core.tk.Tk()
    app = StandaloneApp(root, "s3s4")
    # auto_start() already scheduled by UnifiedStressApp.__init__ (s3_s4_reboot.py:952)
    root.mainloop()


if __name__ == "__main__":
    main()
