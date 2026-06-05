// 默认模式
let clipMode = 'fullpage';

// 加载保存的设置
chrome.storage.local.get(['apiUrl', 'clipMode'], (result) => {
  if (result.apiUrl) {
    document.getElementById('api-url').value = result.apiUrl;
  }
  if (result.clipMode) {
    clipMode = result.clipMode;
    updateModeButtons();
  }
});

// 模式选择
document.getElementById('btn-fullpage').addEventListener('click', () => setMode('fullpage'));
document.getElementById('btn-visible').addEventListener('click', () => setMode('visible'));
document.getElementById('btn-selection').addEventListener('click', () => setMode('selection'));

function setMode(mode) {
  clipMode = mode;
  chrome.storage.local.set({ clipMode: mode });
  updateModeButtons();
}

function updateModeButtons() {
  document.querySelectorAll('.mode-btn').forEach(btn => btn.classList.remove('active'));
  document.getElementById(`btn-${clipMode}`).classList.add('active');
}

// 剪藏按钮
document.getElementById('btn-clip').addEventListener('click', async () => {
  const btn = document.getElementById('btn-clip');
  const statusEl = document.getElementById('status');
  const resultEl = document.getElementById('result');

  btn.disabled = true;
  btn.textContent = '⏳ 处理中...';
  statusEl.textContent = '';
  resultEl.className = 'result';
  resultEl.style.display = 'none';

  try {
    // 获取当前标签页
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

    // 根据模式执行不同的截图策略
    let imageDataUrl;
    let sourceUrl = tab.url;

    if (clipMode === 'selection') {
      // 选中内容：提取选中的HTML文本
      const results = await chrome.scripting.executeScript({
        target: { tabId: tab.id },
        func: () => {
          const selection = window.getSelection();
          if (!selection || selection.isCollapsed) {
            return { error: '请先在页面上选中要保存的内容' };
          }
          // 获取选中内容的HTML
          const range = selection.getRangeAt(0);
          const container = document.createElement('div');
          container.appendChild(range.cloneContents());
          return {
            html: container.innerHTML,
            text: selection.toString(),
            title: document.title,
          };
        },
      });
      const data = results[0].result;
      if (data.error) {
        throw new Error(data.error);
      }
      // 将选中内容作为文本上传
      await uploadText(data, sourceUrl, tab.title);
    } else {
      // 整页或可见区域截图
      imageDataUrl = await chrome.tabs.captureVisibleTab(tab.windowId, {
        format: 'png',
      });
      await uploadImage(imageDataUrl, sourceUrl);
    }

    statusEl.textContent = '✅ 剪藏成功！';
    resultEl.className = 'result success';
    resultEl.style.display = 'block';
    resultEl.innerHTML = `<p>知识已保存到知识库</p><p><a id="link-kb">在知识库中查看</a></p>`;
    document.getElementById('link-kb').addEventListener('click', () => {
      const apiUrl = document.getElementById('api-url').value || 'http://localhost:3000';
      chrome.tabs.create({ url: apiUrl });
    });
  } catch (err) {
    statusEl.textContent = '';
    resultEl.className = 'result error';
    resultEl.style.display = 'block';
    resultEl.textContent = `❌ 剪藏失败：${err.message}`;
  } finally {
    btn.disabled = false;
    btn.textContent = '🚀 立即剪藏';
  }
});

// 上传图片到知识库
async function uploadImage(dataUrl, sourceUrl) {
  const apiUrl = (document.getElementById('api-url').value || 'http://localhost:8000').replace(/\/$/, '');

  // Data URL 转 Blob
  const response = await fetch(dataUrl);
  const blob = await response.blob();

  const formData = new FormData();
  formData.append('file', blob, `screenshot-${Date.now()}.png`);
  formData.append('source_url', sourceUrl);

  const uploadResponse = await fetch(`${apiUrl}/api/upload/`, {
    method: 'POST',
    body: formData,
  });

  if (!uploadResponse.ok) {
    const err = await uploadResponse.json().catch(() => ({}));
    throw new Error(err.detail || `上传失败 (${uploadResponse.status})`);
  }

  return uploadResponse.json();
}

// 上传文本到知识库
async function uploadText(data, sourceUrl, pageTitle) {
  const apiUrl = (document.getElementById('api-url').value || 'http://localhost:8000').replace(/\/$/, '');

  // 将文本转为Blob上传
  const textContent = `# ${data.title || pageTitle}\n\n> 来源：${sourceUrl}\n\n${data.text}`;
  const blob = new Blob([textContent], { type: 'text/plain' });

  const formData = new FormData();
  formData.append('file', blob, `clip-${Date.now()}.txt`);
  formData.append('source_url', sourceUrl);

  const uploadResponse = await fetch(`${apiUrl}/api/upload/`, {
    method: 'POST',
    body: formData,
  });

  if (!uploadResponse.ok) {
    const err = await uploadResponse.json().catch(() => ({}));
    throw new Error(err.detail || `上传失败 (${uploadResponse.status})`);
  }

  return uploadResponse.json();
}

// 打开知识库
document.getElementById('btn-open-kb').addEventListener('click', (e) => {
  e.preventDefault();
  const apiUrl = document.getElementById('api-url').value || 'http://localhost:3000';
  chrome.tabs.create({ url: apiUrl });
});

// 保存API地址
document.getElementById('api-url').addEventListener('change', (e) => {
  chrome.storage.local.set({ apiUrl: e.target.value });
});
