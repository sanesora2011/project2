import type { KnowledgeItem } from '../types';
import { useNavigate } from 'react-router-dom';

interface Props {
  item: KnowledgeItem;
  compact?: boolean;
}

export function KnowledgeCard({ item, compact }: Props) {
  const navigate = useNavigate();

  return (
    <div
      onClick={() => navigate(`/item/${item.id}`)}
      style={{
        background: 'var(--color-card)',
        border: '1px solid var(--color-border)',
        borderRadius: '8px',
        padding: compact ? '12px' : '16px',
        cursor: 'pointer',
        marginBottom: '12px',
        transition: 'box-shadow 0.2s',
      }}
      onMouseEnter={(e) => (e.currentTarget.style.boxShadow = '0 2px 8px rgba(0,0,0,0.1)')}
      onMouseLeave={(e) => (e.currentTarget.style.boxShadow = 'none')}
    >
      <div style={{ display: 'flex', gap: '12px' }}>
        <div style={{ flex: 1 }}>
          <h3 style={{ fontSize: compact ? '14px' : '16px', marginBottom: '4px' }}>
            {item.title || '处理中...'}
          </h3>
          <p style={{
            fontSize: '12px', color: 'var(--color-text-secondary)',
            marginBottom: '8px',
            overflow: 'hidden',
            display: '-webkit-box',
            WebkitLineClamp: 2,
            WebkitBoxOrient: 'vertical',
          }}>
            {item.summary || item.content_text || '等待AI处理...'}
          </p>
          <div style={{ display: 'flex', gap: '6px', alignItems: 'center', flexWrap: 'wrap' }}>
            {item.tags.map((tag) => (
              <span key={tag.id} style={{
                background: tag.color + '15', color: tag.color,
                padding: '1px 8px', borderRadius: '10px', fontSize: '11px',
              }}>
                {tag.name}
              </span>
            ))}
            <span style={{ color: 'var(--color-text-secondary)', fontSize: '11px' }}>
              {formatTime(item.created_at)} · {item.file_type === 'image' ? '📷截图' : '📄文件'}
            </span>
          </div>
        </div>
        {/* 缩略图 */}
        {item.thumbnail_path && (
          <img
            src={`/uploads/${item.thumbnail_path}`}
            alt=""
            loading="lazy"
            style={{
              width: compact ? '60px' : '80px',
              height: compact ? '45px' : '60px',
              objectFit: 'cover',
              borderRadius: '4px',
              flexShrink: 0,
            }}
          />
        )}
      </div>
    </div>
  );
}

/** 格式化时间为相对时间 */
function formatTime(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const minutes = Math.floor(diff / 60000);
  if (minutes < 1) return '刚刚';
  if (minutes < 60) return `${minutes}分钟前`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}小时前`;
  const days = Math.floor(hours / 24);
  if (days < 30) return `${days}天前`;
  return new Date(dateStr).toLocaleDateString('zh-CN');
}
