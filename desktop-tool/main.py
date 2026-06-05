"""知识库桌面截图工具——系统托盘 + 全局快捷键。"""
import threading
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw
from pynput import keyboard
import pystray
from screenshot import ScreenshotTool
from config import load_config


# 全局热键组合键映射
HOTKEY_MAP = {
    "ctrl+shift+k": {keyboard.Key.ctrl_l, keyboard.Key.shift_l, keyboard.KeyCode.from_char("k")},
    "ctrl+shift+s": {keyboard.Key.ctrl_l, keyboard.Key.shift_l, keyboard.KeyCode.from_char("s")},
}


class DesktopApp:
    """桌面截图工具主程序。"""

    def __init__(self):
        self.config = load_config()
        self.screenshot_tool = ScreenshotTool()
        self.tray_icon = None
        self.hotkey_listener = None
        self.current_keys = set()

    def start(self):
        """启动应用：系统托盘 + 全局热键监听。"""
        # 创建系统托盘图标
        icon = self._create_tray_icon()

        # 启动热键监听（在后台线程中）
        self.hotkey_listener = keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release,
        )
        self.hotkey_listener.start()

        print("🚀 知识库桌面工具已启动")
        print(f"📸 全局快捷键：{self.config['hotkey']}")
        print("📋 右键托盘图标查看更多选项")

        # 运行托盘（阻塞主线程）
        icon.run()

    def _create_tray_icon(self):
        """创建系统托盘图标和菜单。"""
        # 创建简单图标（蓝色方形）
        image = Image.new("RGB", (64, 64), "#3B82F6")
        draw = ImageDraw.Draw(image)
        draw.text((18, 14), "KB", fill="white")

        # 右键菜单
        menu = pystray.Menu(
            pystray.MenuItem("📸 截图 (Ctrl+Shift+K)", self._on_screenshot_click),
            pystray.MenuItem("📁 打开知识库", self._on_open_kb),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("❌ 退出", self._on_exit),
        )

        self.tray_icon = pystray.Icon("knowledge_base", image, "知识库截图工具", menu)
        return self.tray_icon

    def _on_key_press(self, key):
        """键盘按下事件——检测热键组合。"""
        try:
            self.current_keys.add(key)
        except Exception:
            pass

        # 检查是否匹配热键
        hotkey_combo = self.config.get("hotkey", "ctrl+shift+k")
        if hotkey_combo in HOTKEY_MAP:
            target_keys = HOTKEY_MAP[hotkey_combo]
            if target_keys.issubset(self.current_keys):
                print("📸 快捷键触发截图...")
                # 在主线程中执行截图
                threading.Thread(target=self._take_screenshot, daemon=True).start()

    def _on_key_release(self, key):
        """键盘释放事件。"""
        try:
            self.current_keys.discard(key)
        except KeyError:
            pass

    def _take_screenshot(self):
        """在后台线程中执行截图。"""
        self.screenshot_tool.take_screenshot()

    def _on_screenshot_click(self, icon, item):
        """托盘菜单点击截图。"""
        self._take_screenshot()

    def _on_open_kb(self, icon, item):
        """打开知识库网页。"""
        import webbrowser
        api_url = self.config.get("api_url", "http://localhost:8000").rstrip("/")
        # 用默认浏览器打开前端地址
        frontend_url = api_url.replace(":8000", ":3000")
        webbrowser.open(frontend_url)

    def _on_exit(self, icon, item):
        """退出程序。"""
        print("👋 知识库桌面工具已退出")
        if self.hotkey_listener:
            self.hotkey_listener.stop()
        if self.tray_icon:
            self.tray_icon.stop()
        os._exit(0)


if __name__ == "__main__":
    app = DesktopApp()
    app.start()
