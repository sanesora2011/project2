import apiClient from './client';
import type { KnowledgeItem, ListResponse } from '../types';

/** 获取知识条目列表 */
export async function fetchItems(params: {
  page?: number;
  page_size?: number;
  category_id?: string;
  tag_id?: string;
  status?: string;
}): Promise<ListResponse<KnowledgeItem>> {
  const { data } = await apiClient.get('/items', { params });
  return data;
}

/** 获取单个条目详情 */
export async function fetchItem(id: string): Promise<KnowledgeItem> {
  const { data } = await apiClient.get(`/items/${id}`);
  return data;
}

/** 更新条目 */
export async function updateItem(
  id: string,
  payload: { title?: string; category_id?: string; tag_ids?: string[] }
): Promise<KnowledgeItem> {
  const { data } = await apiClient.patch(`/items/${id}`, payload);
  return data;
}

/** 删除条目 */
export async function deleteItem(id: string): Promise<void> {
  await apiClient.delete(`/items/${id}`);
}

/** 导出知识库 */
export function getExportUrl(categoryId?: string): string {
  const params = categoryId ? `?category_id=${categoryId}` : '';
  return `/api/export/markdown${params}`;
}

/** 搜索 */
export async function searchItems(
  q: string,
  page = 1,
  page_size = 20
): Promise<ListResponse<KnowledgeItem>> {
  const { data } = await apiClient.get('/search', { params: { q, page, page_size } });
  return data;
}
