import { UploadZone } from '../components/UploadZone';

export function UploadPage() {
  return (
    <div style={{ maxWidth: '600px', margin: '40px auto' }}>
      <h2 style={{ marginBottom: '20px' }}>📤 添加知识</h2>
      <UploadZone />
      <p style={{
        marginTop: '16px', color: 'var(--color-text-secondary)',
        fontSize: '13px', textAlign: 'center',
      }}>
        上传后系统会自动进行 OCR 识别和 AI 整理
      </p>
    </div>
  );
}
