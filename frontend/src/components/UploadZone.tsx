import { useState, useCallback, DragEvent, useEffect } from 'react';
import { uploadFile } from '../api/upload';
import { useNavigate } from 'react-router-dom';
import type { KnowledgeItem } from '../types';

export function UploadZone() {
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const [pastePreview, setPastePreview] = useState<string | null>(null);
  const navigate = useNavigate();

  const handleUpload = useCallback(async (file: File) => {
    setUploading(true);
    try {
      const item: KnowledgeItem = await uploadFile(file);
      navigate(`/item/${item.id}`);
    } catch (err) {
      alert('上传失败，请重试');
    } finally {
      setUploading(false);
    }
  }, [navigate]);

  const handleDrop = (e: DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file) handleUpload(file);
  };

  // 剪贴板粘贴支持
  useEffect(() => {
    const handlePaste = (e: ClipboardEvent) => {
      const items = e.clipboardData?.items;
      if (!items) return;

      for (const item of items) {
        if (item.type.startsWith('image/')) {
          e.preventDefault();
          const blob = item.getAsFile();
          if (blob) {
            setPastePreview(URL.createObjectURL(blob));
            // 自动上传剪贴板图片
            handleUpload(new File([blob], `clipboard-${Date.now()}.png`, { type: blob.type }));
          }
          break;
        }
      }
    };

    document.addEventListener('paste', handlePaste);
    return () => document.removeEventListener('paste', handlePaste);
  }, [handleUpload]);

  const isMobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);

  return (
    <div>
      <div
        onDrop={handleDrop}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        style={{
          border: `2px dashed ${dragOver ? 'var(--color-primary)' : 'var(--color-border)'}`,
          borderRadius: '12px',
          padding: '48px 24px',
          textAlign: 'center',
          background: dragOver ? '#EFF6FF' : 'var(--color-card)',
          transition: 'all 0.2s',
        }}
      >
        <p style={{ fontSize: '36px', marginBottom: '12px' }}>
          {uploading ? '⏳' : '📤'}
        </p>
        <p style={{ fontSize: '16px', fontWeight: 600, marginBottom: '8px' }}>
          {uploading ? '上传中...' : '拖拽文件到此处上传'}
        </p>
        <p style={{ color: 'var(--color-text-secondary)', fontSize: '13px', marginBottom: '16px' }}>
          支持 JPG、PNG、GIF、PDF、Word 等格式 · 也可直接粘贴截图
        </p>
        <div style={{ display: 'flex', gap: '12px', justifyContent: 'center', flexWrap: 'wrap' }}>
          <label style={{
            display: 'inline-block', padding: '8px 24px',
            background: 'var(--color-primary)', color: '#fff',
            borderRadius: '8px', cursor: 'pointer', fontSize: '14px',
          }}>
            📁 选择文件
            <input
              type="file"
              hidden
              accept="image/*,.pdf,.doc,.docx,.txt,.md"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) handleUpload(file);
              }}
            />
          </label>

          {/* 移动端拍照按钮 */}
          {isMobile && (
            <label style={{
              display: 'inline-block', padding: '8px 24px',
              background: '#22C55E', color: '#fff',
              borderRadius: '8px', cursor: 'pointer', fontSize: '14px',
            }}>
              📷 拍照
              <input
                type="file"
                hidden
                accept="image/*"
                capture="environment"
                onChange={(e) => {
                  const file = e.target.files?.[0];
                  if (file) handleUpload(file);
                }}
              />
            </label>
          )}
        </div>
      </div>

      {/* 剪贴板预览 */}
      {pastePreview && !uploading && (
        <div style={{ marginTop: '16px', textAlign: 'center' }}>
          <p style={{ fontSize: '13px', color: 'var(--color-text-secondary)', marginBottom: '8px' }}>
            📋 剪贴板图片已自动上传
          </p>
          <img src={pastePreview} alt="剪贴板预览" style={{ maxWidth: '200px', maxHeight: '150px', borderRadius: '8px' }} />
        </div>
      )}

      <p style={{
        marginTop: '16px', color: 'var(--color-text-secondary)',
        fontSize: '13px', textAlign: 'center',
      }}>
        💡 提示：在任意界面按 Ctrl+V 即可粘贴截图直接上传
      </p>
    </div>
  );
}
