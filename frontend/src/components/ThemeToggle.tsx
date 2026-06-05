import { useState, useEffect } from 'react';

export function ThemeToggle() {
  const [dark, setDark] = useState(() => {
    return localStorage.getItem('theme') === 'dark';
  });

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
    localStorage.setItem('theme', dark ? 'dark' : 'light');
  }, [dark]);

  return (
    <button
      onClick={() => setDark(!dark)}
      style={{
        background: 'transparent',
        border: '1px solid var(--color-border)',
        borderRadius: '8px',
        padding: '4px 10px',
        cursor: 'pointer',
        fontSize: '16px',
        lineHeight: 1,
      }}
      title={dark ? '切换到浅色模式' : '切换到深色模式'}
    >
      {dark ? '☀️' : '🌙'}
    </button>
  );
}
