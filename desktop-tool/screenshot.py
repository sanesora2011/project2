"""截图功能——全屏截图 + 区域选择 + 上传。"""
import tkinter as tk
from PIL import ImageGrab, Image
import httpx
from pathlib import Path
from datetime import datetime
from config import load_config


class ScreenshotTool:
    """截图工具——截取全屏后让用户框选区域。"""

    def __init__(self):
        self.config = load_config()
        self.window = None
        self.start_x = None
        self.start_y = None
        self.rect = None
        self.screenshot = None
        self.result_callback = None

    def take_screenshot(self, callback=None):
        """截取全屏并显示区域选择窗口。"""
        self.result_callback = callback

        # 截取全屏
        self.screenshot = ImageGrab.grab()

        # 创建全屏透明窗口供用户选择区域
        self._create_selection_window()

    def _create_selection_window(self):
        """创建全屏半透明窗口，让用户用鼠标框选截图区域。"""
        self.window = tk.Tk()
        self.window.attributes("-fullscreen", True)
        self.window.attributes("-alpha", 0.3)
        self.window.attributes("-topmost", True)
        self.window.configure(bg="black")

        # 创建Canvas用于绘制选择框
        self.canvas = tk.Canvas(self.window, bg="black", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.rect = None

        # 绑定鼠标事件
        self.canvas.bind("<ButtonPress-1>", self._on_mouse_down)
        self.canvas.bind("<B1-Motion>", self._on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_mouse_up)

        # 键盘事件
        self.window.bind("<Escape>", lambda e: self._cancel())
        self.window.bind("<Return>", lambda e: self._confirm())

        # 提示文字
        self.label = tk.Label(
            self.window,
            text="框选截图区域 | Enter确认 | Esc取消",
            fg="white", bg="black", font=("Microsoft YaHei", 14)
        )
        self.label.place(relx=0.5, rely=0.05, anchor="center")

        self.window.mainloop()

    def _on_mouse_down(self, event):
        self.start_x = event.x
        self.start_y = event.y
        if self.rect:
            self.canvas.delete(self.rect)
        self.rect = self.canvas.create_rectangle(
            event.x, event.y, event.x, event.y,
            outline="#3B82F6", width=2,
            fill="#3B82F620"
        )

    def _on_mouse_drag(self, event):
        if self.rect:
            self.canvas.coords(self.rect, self.start_x, self.start_y, event.x, event.y)

    def _on_mouse_up(self, event):
        # 裁剪选中区域
        x1 = min(self.start_x, event.x)
        y1 = min(self.start_y, event.y)
        x2 = max(self.start_x, event.x)
        y2 = max(self.start_y, event.y)

        if x2 - x1 > 10 and y2 - y1 > 10:
            self.cropped = self.screenshot.crop((x1, y1, x2, y2))
            self.window.destroy()
            self._save_and_upload()

    def _confirm(self):
        """回车确认——截取全屏。"""
        self.cropped = self.screenshot
        self.window.destroy()
        self._save_and_upload()

    def _cancel(self):
        """取消截图。"""
        self.cropped = None
        self.window.destroy()

    def _save_and_upload(self):
        """保存截图到本地并上传到知识库。"""
        if not self.cropped:
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"

        # 本地保存
        if self.config.get("save_local", True):
            local_dir = Path(self.config.get("local_dir", ""))
            local_dir.mkdir(parents=True, exist_ok=True)
            filepath = local_dir / filename
            self.cropped.save(filepath, "PNG")
            print(f"截图已保存到：{filepath}")

        # 上传到知识库
        if self.config.get("auto_upload", True):
            self._upload(self.cropped, filename)

        if self.result_callback:
            self.result_callback(True)

    def _upload(self, image: Image.Image, filename: str):
        """上传截图到知识库API。"""
        import io
        api_url = self.config.get("api_url", "http://localhost:8000").rstrip("/")

        # 将PIL图像转为字节流
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)

        try:
            with httpx.Client(timeout=30.0) as client:
                files = {"file": (filename, buffer, "image/png")}
                response = client.post(f"{api_url}/api/upload/", files=files)
                if response.status_code in (200, 202):
                    print(f"✅ 截图已上传到知识库")
                else:
                    print(f"❌ 上传失败：{response.status_code}")
        except Exception as e:
            print(f"❌ 上传失败：{e}")
