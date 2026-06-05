import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { fetchItem, deleteItem } from '../api/items';
import type { KnowledgeItem } from '../types';
import apiClient from '../api/client';

export function DetailPage() {
  const { id } = useParams<{ id: string }>();
  const [item, setItem] = useState<KnowledgeItem | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (id) fetchItem(id).then(setItem);
  }, [id]);

  // 轮询：如果还在处理中，每3秒刷新
  useEffect(() => {
    if (!item || item.status === 'ready' || item.status === 'failed') return;
    const timer = setInterval(() => {
      if (id) fetchItem(id).then(setItem);
    }, 3000);
    return () => clearInterval(timer);
  }, [item?.status, id]);

  if (!item) return <p>加载中...</p>;

  const handleDelete = async () => {
    if (!confirm('确定删除该知识条目？')) return;
    await deleteItem(item.id);
    navigate('/');
  };

  return (
    <div style={{ maxWidth: '800px', margin: '0 auto' }}>
      {/* 状态提示 */}
      {item.status === 'processing' && (
        <div style={{
          background: '#FEF3C7', padding: '12px', borderRadius: '8px',
          marginBottom: '16px', fontSize: '14px',
        }}>
          ⏳ AI正在处理中，请稍候...
        </div>
      )}

      {/* 原始截图/文件 */}
      <div style={{
        background: 'var(--color-card)', borderRadius: '8px',
        padding: '16px', marginBottom: '16px', border: '1px solid var(--color-border)',
      }}>
        <img
          src={`/uploads/${item.file_path}`}
          alt={item.title || ''}
          loading="lazy"
          style={{ maxWidth: '100%', maxHeight: '500px', objectFit: 'contain' }}
        />
      </div>

      {/* AI处理结果 */}
      <div style={{ background: 'var(--color-card)', borderRadius: '8px', padding: '16px', border: '1px solid var(--color-border)' }}>
        <h1 style={{ fontSize: '20px', marginBottom: '12px' }}>
          {item.title || '处理中...'}
        </h1>

        <div style={{ marginBottom: '16px' }}>
          <p style={{ color: 'var(--color-text-secondary)', fontSize: '13px', marginBottom: '4px' }}>
            📁 {item.category?.icon} {item.category?.name || '未分类'}
          </p>
          <div style={{ display: 'flex', gap: '4px', flexWrap: 'wrap' }}>
            {item.tags.map((tag) => (
              <span key={tag.id} style={{
                background: tag.color + '15', color: tag.color,
                padding: '2px 10px', borderRadius: '12px', fontSize: '12px',
              }}>
                {tag.name}
              </span>
            ))}
          </div>
        </div>

        {item.summary && (
          <div style={{
            background: 'var(--color-bg)', padding: '12px',
            borderRadius: '6px', marginBottom: '16px',
          }}>
            <strong>💡 AI摘要</strong>
            <p style={{ marginTop: '4px', color: 'var(--color-text-secondary)' }}>{item.summary}</p>
          </div>
        )}

        {item.content_text && (
          <div style={{ marginTop: '16px' }}>
            <h3 style={{ marginBottom: '8px' }}>📝 OCR文本</h3>
            <pre style={{
              background: 'var(--color-bg)', padding: '12px',
              borderRadius: '6px', fontSize: '13px',
              whiteSpace: 'pre-wrap', wordBreak: 'break-word',
            }}>
              {item.content_text}
            </pre>
          </div>
        )}

        {item.source_url && (
          <p style={{ marginTop: '12px', fontSize: '13px' }}>
            🔗 <a href={item.source_url} target="_blank" rel="noopener">
              {item.source_url}
            </a>
          </p>
        )}

        {/* 相关推荐 */}
        <RelatedItems itemId={item.id} />

        <div style={{ marginTop: '20px', display: 'flex', gap: '8px' }}>
          <button
            onClick={handleDelete}
            style={{
              padding: '8px 20px', background: '#EF4444', color: '#fff',
              border: 'none', borderRadius: '6px', cursor: 'pointer',
            }}
          >
            删除
          </button>
        </div>
      </div>
    </div>
  );
}

/** 相关推荐组件 */
function RelatedItems({ itemId }: { itemId: string }) {
  const [related, setRelated] = useState<KnowledgeItem[]>([]);

  useEffect(() => {
    apiClient.get(`/semantic-search/related/${itemId}`, { params: { limit: 5 } })
      .then((res) => setRelated(res.data))
      .catch(() => {});
  }, [itemId]);

  if (related.length === 0) return null;

  return (
    <div style={{ marginTop: '20px' }}>
      <h3 style={{ marginBottom: '12px', fontSize: '16px' }}>📋 相关推荐</h3>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
        {related.map((item) => (
          <div
            key={item.id}
            onClick={() => window.location.href = `/item/${item.id}`}
            style={{
              padding: '10px 14px',
              background: 'var(--color-bg)',
              borderRadius: '6px',
              cursor: 'pointer',
              border: '1px solid var(--color-border)',
            }}
          >
            <div style={{ fontWeight: 500, fontSize: '14px', marginBottom: '4px' }}>
              {item.title || '未命名'}
            </div>
            <div style={{ fontSize: '12px', color: 'var(--color-text-secondary)' }}>
              {item.summary?.substring(0, 80) || ''}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
