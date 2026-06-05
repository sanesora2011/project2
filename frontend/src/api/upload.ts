import apiClient from './client';
import type { KnowledgeItem } from '../types';

/** 上传文件 */
export async function uploadFile(file: File, sourceUrl = ''): Promise<KnowledgeItem> {
  const formData = new FormData();
  formData.append('file', file);
  if (sourceUrl) {
    formData.append('source_url', sourceUrl);
  }
  const { data } = await apiClient.post('/upload/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
}
