# 知识库桌面截图工具

## 安装

```bash
pip install -r requirements.txt
```

## 使用

```bash
python main.py
```

- **Ctrl+Shift+K**：框选截图区域并自动上传
- **系统托盘右键菜单**：手动截图、打开知识库、退出
- 截图自动保存到 `~/Pictures/KnowledgeBase/`

## 配置

配置文件位于 `~/.knowledge-base/config.json`：

```json
{
  "api_url": "http://localhost:8000",
  "hotkey": "ctrl+shift+k",
  "auto_upload": true,
  "save_local": true,
  "local_dir": "~/Pictures/KnowledgeBase"
}
```
