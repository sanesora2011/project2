import apiClient from './client';
import type { Tag } from '../types';

export async function fetchTags(): Promise<Tag[]> {
  const { data } = await apiClient.get('/tags/');
  return data;
}
