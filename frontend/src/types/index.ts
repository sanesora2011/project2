/** 知识条目状态 */
export type ItemStatus = 'pending' | 'processing' | 'ready' | 'failed';

/** 分类 */
export interface Category {
  id: string;
  name: string;
  icon: string;
  parent_id: string | null;
  sort_order: number;
  item_count: number;
}

/** 标签 */
export interface Tag {
  id: string;
  name: string;
  color: string;
  usage_count: number;
}

/** 知识条目 */
export interface KnowledgeItem {
  id: string;
  title: string | null;
  content_text: string | null;
  summary: string | null;
  source_url: string | null;
  file_path: string;
  file_type: string;
  thumbnail_path: string | null;
  category: Category | null;
  tags: Tag[];
  status: ItemStatus;
  created_at: string;
  updated_at: string;
}

/** 分页列表响应 */
export interface ListResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}
