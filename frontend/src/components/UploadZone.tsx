import { useState, useCallback, DragEvent } from 'react';
import { uploadFile } from '../api/upload';
import { useNavigate } from 'react-router-dom';
import type { KnowledgeItem } from '../types';

export function UploadZone() {
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const navigate = useNavigate();

  const handleUpload = useCallback(async (file: File) => {
    setUploading(true);
    try {
      const item: KnowledgeItem = await uploadFile(file);
      alert(`上传成功！文件正在后台处理中，处理完成后即可搜索。`);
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

  return (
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
        支持 JPG、PNG、GIF、PDF、Word 等格式
      </p>
      <label style={{
        display: 'inline-block', padding: '8px 24px',
        background: 'var(--color-primary)', color: '#fff',
        borderRadius: '8px', cursor: 'pointer', fontSize: '14px',
      }}>
        选择文件
        <input
          type="file"
          hidden
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) handleUpload(file);
          }}
        />
      </label>
    </div>
  );
}
