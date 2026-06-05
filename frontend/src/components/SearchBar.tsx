import { useState, FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';

export function SearchBar() {
  const [query, setQuery] = useState('');
  const navigate = useNavigate();

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      navigate(`/search?q=${encodeURIComponent(query.trim())}`);
    }
  };

  return (
    <form onSubmit={handleSubmit} style={{ marginBottom: '16px' }}>
      <input
        type="search"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="🔍 搜索知识库...（支持关键词）"
        style={{
          width: '100%', padding: '10px 16px',
          border: '1px solid var(--color-border)',
          borderRadius: '8px', fontSize: '14px',
          outline: 'none',
        }}
      />
    </form>
  );
}
