// User types
export interface User {
  id: number;
  email: string;
  is_active: boolean;
  created_at: string;
}

export interface UserCreate {
  email: string;
  password: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}

// Platform types
export type Platform = 'youtube' | 'reddit' | 'weibo' | 'douyin' | 'wechat';

export interface PlatformSource {
  id: number;
  platform: Platform;
  keyword: string;
  enabled: boolean;
  created_at: string;
}

export interface PlatformSourceCreate {
  platform: Platform;
  keyword: string;
  enabled?: boolean;
}

// Content types
export interface ContentItem {
  id: number;
  platform: string;
  title: string;
  url: string;
  author?: string;
  cover_url?: string;
  content?: string;
  publish_time?: string;
  fetch_time: string;
  raw_data?: any;
  ai_analysis?: AIAnalysis;
}

export interface ContentItemWithAnalysis extends ContentItem {
  ai_analysis?: AIAnalysis;
}

// AI Analysis types
export interface AIAnalysis {
  id: number;
  content_id: number;
  score: number;
  summary: string;
  reasons?: string[];
  sentiment?: string;
  engagement_prediction?: string;
  viral_keywords?: string[];
  created_at: string;
}

export interface ViralScoreResponse {
  score: number;
  summary: string;
  reasons: string[];
  sentiment: string;
  engagement_prediction: string;
  viral_keywords: string[];
}

// Task Log types
export type TaskStatus = 'pending' | 'running' | 'succeeded' | 'failed';

export interface TaskLog {
  id: number;
  task_name: string;
  status: TaskStatus;
  message?: string;
  details?: string;
  run_time: string;
  duration_seconds?: number;
}

// API Response types
export interface ApiResponse<T = any> {
  data?: T;
  message?: string;
  error?: string;
  status?: number;
}

export interface PaginatedResponse<T = any> {
  data: T[];
  total?: number;
  page?: number;
  limit?: number;
}

// Dashboard stats
export interface DashboardStats {
  today_content: number;
  total_content: number;
  platform_stats: Array<{
    platform: string;
    count: number;
  }>;
  recent_trending: Array<{
    content_id: number;
    title: string;
    platform: string;
    score: number;
    summary: string;
  }>;
}

// Form types
export interface LoginFormData {
  email: string;
  password: string;
}

export interface RegisterFormData {
  email: string;
  password: string;
  confirmPassword: string;
}

export interface PlatformFormData {
  platform: Platform;
  keyword: string;
  enabled: boolean;
}

export interface PushSettingsFormData {
  enabled: boolean;
  email: string;
  time: string;
}

// Settings types
export interface Settings {
  ai_model: string;
  api_keys: {
    zhipu?: string;
    youtube?: string;
    reddit?: string;
  };
  push: {
    daily_enabled: boolean;
    email: string;
    time: string;
  };
  data_retention_days: number;
  fetch_interval_minutes: number;
}