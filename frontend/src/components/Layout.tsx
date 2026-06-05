import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { DetailPanel } from './DetailPanel';
import { useState } from 'react';
import type { KnowledgeItem } from '../types';

export function Layout() {
  const [selectedItem, setSelectedItem] = useState<KnowledgeItem | null>(null);

  return (
    <div className="layout-desktop layout-tablet layout-mobile">
      <Sidebar />
      <main style={{ overflow: 'auto', padding: '16px' }}>
        <Outlet context={{ selectedItem, setSelectedItem }} />
      </main>
      {selectedItem && (
        <DetailPanel item={selectedItem} onClose={() => setSelectedItem(null)} />
      )}
    </div>
  );
}
