// 快捷键命令处理
chrome.commands.onCommand.addListener(async (command) => {
  if (command === 'clip-page') {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab) return;

    try {
      // 截取可见区域
      const dataUrl = await chrome.tabs.captureVisibleTab(tab.windowId, {
        format: 'png',
      });

      // 获取保存的API地址
      const { apiUrl } = await chrome.storage.local.get('apiUrl');
      const baseUrl = (apiUrl || 'http://localhost:8000').replace(/\/$/, '');

      // Data URL 转 Blob
      const response = await fetch(dataUrl);
      const blob = await response.blob();

      const formData = new FormData();
      formData.append('file', blob, `screenshot-${Date.now()}.png`);
      formData.append('source_url', tab.url);

      const uploadResponse = await fetch(`${baseUrl}/api/upload/`, {
        method: 'POST',
        body: formData,
      });

      if (uploadResponse.ok) {
        // 通知用户
        chrome.action.setBadgeText({ text: 'OK' });
        chrome.action.setBadgeBackgroundColor({ color: '#22C55E' });
        setTimeout(() => chrome.action.setBadgeText({ text: '' }), 3000);
      } else {
        chrome.action.setBadgeText({ text: 'ERR' });
        chrome.action.setBadgeBackgroundColor({ color: '#EF4444' });
        setTimeout(() => chrome.action.setBadgeText({ text: '' }), 3000);
      }
    } catch (err) {
      console.error('剪藏失败:', err);
      chrome.action.setBadgeText({ text: 'ERR' });
      chrome.action.setBadgeBackgroundColor({ color: '#EF4444' });
      setTimeout(() => chrome.action.setBadgeText({ text: '' }), 3000);
    }
  }
});
