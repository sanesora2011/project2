// 内容脚本：监听来自popup的消息
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'getSelection') {
    const selection = window.getSelection();
    if (selection && !selection.isCollapsed) {
      sendResponse({
        text: selection.toString(),
        html: selection.getRangeAt(0).cloneContents().textContent,
      });
    } else {
      sendResponse({ error: '没有选中内容' });
    }
  } else if (request.action === 'getPageInfo') {
    sendResponse({
      title: document.title,
      url: window.location.href,
      description: document.querySelector('meta[name="description"]')?.content || '',
    });
  }
  return true;
});
