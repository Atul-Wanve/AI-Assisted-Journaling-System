import axios from "axios";

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export interface JournalEntry {
  id: number;
  user_id: string;
  title?: string;
  content: string;
  ambience?: string;
  created_at: string;
  updated_at?: string;
  mood_label?: string;
  mood_score?: string;
}

export interface Insight {
  total_entries: number;
  top_emotion: string;
  most_used_ambience?: string;
  recent_keywords: string[];
}

export interface AnalyzeResponse {
  emotion: string;
  keywords: string[];
  summary: string;
}

const DEFAULT_USER_ID = "demo-user";

export async function fetchEntries(userId: string = DEFAULT_USER_ID): Promise<JournalEntry[]> {
  const res = await axios.get(`${BASE_URL}/api/journal/${userId}`);
  return res.data;
}

export async function createEntry(payload: { 
  user_id: string; 
  ambience?: string; 
  title?: string; 
  content: string; 
}): Promise<JournalEntry> {
  const res = await axios.post(`${BASE_URL}/api/journal`, payload);
  return res.data;
}

export async function fetchInsights(userId: string = DEFAULT_USER_ID): Promise<Insight> {
  const res = await axios.get(`${BASE_URL}/api/journal/insights/${userId}`);
  return res.data;
}

export async function analyzeText(text: string): Promise<AnalyzeResponse> {
  const res = await axios.post(`${BASE_URL}/api/analyze`, { text });
  return res.data;
}

export async function analyzeText(text: string): Promise<AnalyzeResponse> {
  const res = await axios.post(`${BASE_URL}/api/journal/analyze`, { text });
  return res.data;
}
