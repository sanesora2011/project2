import type { KnowledgeItem } from '../types';

interface Props {
  item: KnowledgeItem;
  onClose: () => void;
}

export function DetailPanel({ item, onClose }: Props) {
  return (
    <aside style={{
      background: 'var(--color-card)',
      borderLeft: '1px solid var(--color-border)',
      padding: '16px',
      overflow: 'auto',
      fontSize: '13px',
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
        <h3 style={{ fontSize: '14px' }}>📋 快速详情</h3>
        <button onClick={onClose} style={{ border: 'none', background: 'none', cursor: 'pointer' }}>
          ✕
        </button>
      </div>

      <div style={{ lineHeight: 2 }}>
        <p>📅 {new Date(item.created_at).toLocaleDateString('zh-CN')}</p>
        <p>📁 {item.category?.icon} {item.category?.name || '未分类'}</p>
        <p>
          🏷️ {item.tags.length > 0
            ? item.tags.map((t) => t.name).join(', ')
            : '无标签'}
        </p>
        <p>🔗 {item.source_url ? '有来源链接' : '来自上传'}</p>
        <p>📄 {item.file_type}</p>
      </div>

      {item.summary && (
        <div style={{
          marginTop: '12px', padding: '10px',
          background: 'var(--color-bg)', borderRadius: '6px',
        }}>
          <strong>💡 AI摘要：</strong>
          <p style={{ marginTop: '4px', color: 'var(--color-text-secondary)' }}>
            {item.summary}
          </p>
        </div>
      )}
    </aside>
  );
}
