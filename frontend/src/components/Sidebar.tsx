import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { fetchCategories } from '../api/categories';
import { fetchTags } from '../api/tags';
import type { Category, Tag } from '../types';
import { ThemeToggle } from './ThemeToggle';

export function Sidebar() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [tags, setTags] = useState<Tag[]>([]);
  const navigate = useNavigate();

  useEffect(() => {
    fetchCategories().then(setCategories);
    fetchTags().then(setTags);
  }, []);

  return (
    <aside style={{
      background: 'var(--color-card)',
      borderRight: '1px solid var(--color-border)',
      padding: '12px',
      overflow: 'auto',
    }}>
      {/* 上传按钮 */}
      <button
        onClick={() => navigate('/upload')}
        style={{
          width: '100%', padding: '10px', marginBottom: '16px',
          background: 'var(--color-primary)', color: '#fff',
          border: 'none', borderRadius: '8px', cursor: 'pointer',
          fontSize: '14px', fontWeight: 600,
        }}
      >
        ➕ 添加知识
      </button>

      {/* 分类列表 */}
      <h3 style={{ fontSize: '14px', color: 'var(--color-text-secondary)', marginBottom: '8px' }}>
        📁 分类
      </h3>
      <nav style={{ marginBottom: '16px' }}>
        <div
          onClick={() => navigate('/')}
          style={{ padding: '6px 10px', cursor: 'pointer', borderRadius: '4px' }}
        >
          📂 全部
        </div>
        {categories.map((cat) => (
          <div
            key={cat.id}
            onClick={() => navigate(`/?category=${cat.id}`)}
            style={{
              padding: '6px 10px', cursor: 'pointer', borderRadius: '4px',
              display: 'flex', justifyContent: 'space-between',
            }}
          >
            <span>{cat.icon} {cat.name}</span>
            <span style={{ color: 'var(--color-text-secondary)', fontSize: '12px' }}>
              {cat.item_count}
            </span>
          </div>
        ))}
      </nav>

      {/* 热门标签 */}
      <h3 style={{ fontSize: '14px', color: 'var(--color-text-secondary)', marginBottom: '8px' }}>
        🏷️ 热门标签
      </h3>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
        {tags.slice(0, 20).map((tag) => (
          <span
            key={tag.id}
            onClick={() => navigate(`/?tag=${tag.id}`)}
            style={{
              background: tag.color + '20', color: tag.color,
              padding: '2px 10px', borderRadius: '12px',
              fontSize: '12px', cursor: 'pointer',
            }}
          >
            {tag.name}
          </span>
        ))}
      </div>

      {/* 主题切换 + 导出 */}
      <div style={{
        marginTop: '20px',
        paddingTop: '12px',
        borderTop: '1px solid var(--color-border)',
        display: 'flex',
        flexDirection: 'column',
        gap: '8px',
      }}>
        <div style={{ display: 'flex', justifyContent: 'center' }}>
          <ThemeToggle />
        </div>
        <button
          onClick={() => window.open('/api/export/markdown', '_blank')}
          style={{
            width: '100%', padding: '6px',
            background: 'transparent',
            border: '1px solid var(--color-border)',
            borderRadius: '6px', cursor: 'pointer',
            fontSize: '12px', color: 'var(--color-text-secondary)',
          }}
        >
          📥 导出知识库
        </button>
      </div>
    </aside>
  );
}
