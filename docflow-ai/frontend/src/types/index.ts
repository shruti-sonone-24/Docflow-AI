export interface User {
  id: string;
  email: string;
  full_name: string;
  role: "admin" | "analyst" | "viewer";
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Document {
  id: string;
  title: string;
  file_type: string;
  raw_content: string;
  status: string;
  category: string | null;
  priority: string | null;
  summary: string | null;
  extracted_data: Record<string, unknown> | null;
  ai_confidence: number | null;
  assigned_to: string | null;
  uploaded_by: string;
  created_at: string;
  updated_at: string;
}

export interface DocumentListResponse {
  documents: Document[];
  total: number;
  page: number;
  page_size: number;
}

export interface ProcessResponse {
  document_id: string;
  workflow_run_id: string;
  status: string;
  message: string;
}

export interface WorkflowStep {
  id: number;
  step_name: string;
  agent_name: string;
  input_data: Record<string, unknown> | null;
  output_data: Record<string, unknown> | null;
  status: string;
  duration_ms: number | null;
  created_at: string;
}

export interface WorkflowRun {
  id: string;
  document_id: string;
  status: string;
  started_at: string;
  completed_at: string | null;
  total_cost_usd: number | null;
  result_summary: string | null;
  steps: WorkflowStep[];
}

export interface DashboardStats {
  total_documents: number;
  total_workflows: number;
  average_confidence: number;
  by_status: Record<string, number>;
  by_category: Record<string, number>;
  by_priority: Record<string, number>;
}
