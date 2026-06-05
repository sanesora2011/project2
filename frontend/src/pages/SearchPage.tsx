import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { searchItems } from '../api/items';
import { SearchBar } from '../components/SearchBar';
import { KnowledgeCard } from '../components/KnowledgeCard';
import type { KnowledgeItem } from '../types';

export function SearchPage() {
  const [searchParams] = useSearchParams();
  const query = searchParams.get('q') || '';
  const [items, setItems] = useState<KnowledgeItem[]>([]);
  const [total, setTotal] = useState(0);

  useEffect(() => {
    if (query) {
      searchItems(query).then((res) => {
        setItems(res.items);
        setTotal(res.total);
      });
    }
  }, [query]);

  return (
    <div>
      <SearchBar />
      {query ? (
        <>
          <p style={{ marginBottom: '12px', color: 'var(--color-text-secondary)', fontSize: '13px' }}>
            搜索「{query}」共找到 {total} 条结果
          </p>
          {items.length === 0 ? (
            <p style={{ textAlign: 'center', color: 'var(--color-text-secondary)', padding: '48px' }}>
              没有找到相关内容
            </p>
          ) : (
            items.map((item) => <KnowledgeCard key={item.id} item={item} compact />)
          )}
        </>
      ) : (
        <p style={{ textAlign: 'center', color: 'var(--color-text-secondary)', padding: '48px' }}>
          请输入搜索关键词
        </p>
      )}
    </div>
  );
}
