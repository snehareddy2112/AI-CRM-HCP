export interface Interaction {
  id?: number;
  hcp_name: string;
  interaction_date?: string;
  interaction_type?: string;
  summary?: string;
  sentiment?: string;
  products_discussed?: string;
  materials_shared?: string;
  follow_up_date?: string;
  next_action?: string;
  created_at?: string;
}