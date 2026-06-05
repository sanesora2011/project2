import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { fetchItems } from '../api/items';
import { SearchBar } from '../components/SearchBar';
import { KnowledgeCard } from '../components/KnowledgeCard';
import type { KnowledgeItem } from '../types';

export function HomePage() {
  const [items, setItems] = useState<KnowledgeItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [searchParams] = useSearchParams();

  const categoryId = searchParams.get('category') || undefined;
  const tagId = searchParams.get('tag') || undefined;

  useEffect(() => {
    fetchItems({ page, category_id: categoryId, tag_id: tagId, status: 'ready' })
      .then((res) => {
        setItems(res.items);
        setTotal(res.total);
      });
  }, [page, categoryId, tagId]);

  return (
    <div>
      <SearchBar />
      <p style={{ marginBottom: '12px', color: 'var(--color-text-secondary)', fontSize: '13px' }}>
        共 {total} 条知识
      </p>
      {items.map((item) => (
        <KnowledgeCard key={item.id} item={item} compact />
      ))}
      {total > 20 && (
        <div style={{ display: 'flex', justifyContent: 'center', gap: '8px', marginTop: '16px' }}>
          <button
            disabled={page <= 1}
            onClick={() => setPage((p) => p - 1)}
            style={{ padding: '6px 16px', borderRadius: '6px', border: '1px solid var(--color-border)' }}
          >
            上一页
          </button>
          <span style={{ lineHeight: '32px', fontSize: '13px' }}>
            第 {page} / {Math.ceil(total / 20)} 页
          </span>
          <button
            disabled={page >= Math.ceil(total / 20)}
            onClick={() => setPage((p) => p + 1)}
            style={{ padding: '6px 16px', borderRadius: '6px', border: '1px solid var(--color-border)' }}
          >
            下一页
          </button>
        </div>
      )}
    </div>
  );
}
