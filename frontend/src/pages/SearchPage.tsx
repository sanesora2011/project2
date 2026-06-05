import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { searchItems } from '../api/items';
import { SearchBar } from '../components/SearchBar';
import { KnowledgeCard } from '../components/KnowledgeCard';
import type { KnowledgeItem } from '../types';
import apiClient from '../api/client';

export function SearchPage() {
  const [searchParams] = useSearchParams();
  const query = searchParams.get('q') || '';
  const [items, setItems] = useState<KnowledgeItem[]>([]);
  const [total, setTotal] = useState(0);
  const [mode, setMode] = useState<'keyword' | 'semantic'>('keyword');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!query) return;
    setLoading(true);

    if (mode === 'keyword') {
      searchItems(query).then((res) => {
        setItems(res.items);
        setTotal(res.total);
        setLoading(false);
      });
    } else {
      // 语义搜索
      apiClient.get('/semantic-search/', { params: { q: query, limit: 20 } })
        .then((res) => {
          setItems(res.data);
          setTotal(res.data.length);
          setLoading(false);
        })
        .catch(() => setLoading(false));
    }
  }, [query, mode]);

  return (
    <div>
      <SearchBar />
      {query ? (
        <>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
            <p style={{ color: 'var(--color-text-secondary)', fontSize: '13px' }}>
              搜索「{query}」共找到 {total} 条结果
            </p>
            <div style={{ display: 'flex', gap: '4px' }}>
              <button
                onClick={() => setMode('keyword')}
                style={{
                  padding: '4px 12px', fontSize: '12px', borderRadius: '6px',
                  border: '1px solid var(--color-border)',
                  background: mode === 'keyword' ? 'var(--color-primary)' : '#fff',
                  color: mode === 'keyword' ? '#fff' : 'var(--color-text)',
                  cursor: 'pointer',
                }}
              >
                🔤 关键词
              </button>
              <button
                onClick={() => setMode('semantic')}
                style={{
                  padding: '4px 12px', fontSize: '12px', borderRadius: '6px',
                  border: '1px solid var(--color-border)',
                  background: mode === 'semantic' ? 'var(--color-primary)' : '#fff',
                  color: mode === 'semantic' ? '#fff' : 'var(--color-text)',
                  cursor: 'pointer',
                }}
              >
                🧠 语义搜索
              </button>
            </div>
          </div>
          {loading ? (
            <p style={{ textAlign: 'center', color: 'var(--color-text-secondary)', padding: '48px' }}>
              搜索中...
            </p>
          ) : items.length === 0 ? (
            <p style={{ textAlign: 'center', color: 'var(--color-text-secondary)', padding: '48px' }}>
              {mode === 'semantic' ? '没有语义相似的内容，试试关键词搜索' : '没有找到相关内容'}
            </p>
          ) : (
            items.map((item) => <KnowledgeCard key={item.id} item={item} compact />)
          )}
        </>
      ) : (
        <div style={{ textAlign: 'center', padding: '48px' }}>
          <p style={{ color: 'var(--color-text-secondary)', marginBottom: '16px' }}>
            支持两种搜索模式：
          </p>
          <div style={{ display: 'flex', gap: '16px', justifyContent: 'center', flexWrap: 'wrap' }}>
            <div style={{ background: 'var(--color-card)', padding: '20px', borderRadius: '8px', border: '1px solid var(--color-border)', maxWidth: '250px' }}>
              <h3 style={{ marginBottom: '8px' }}>🔤 关键词搜索</h3>
              <p style={{ fontSize: '13px', color: 'var(--color-text-secondary)' }}>
                精确匹配标题、OCR文本中的关键词
              </p>
            </div>
            <div style={{ background: 'var(--color-card)', padding: '20px', borderRadius: '8px', border: '1px solid var(--color-border)', maxWidth: '250px' }}>
              <h3 style={{ marginBottom: '8px' }}>🧠 语义搜索</h3>
              <p style={{ fontSize: '13px', color: 'var(--color-text-secondary)' }}>
                用自然语言描述，找到意思相近的内容
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
