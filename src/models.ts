export interface Commitment {
  id?: number;
  lab: string;
  date: string;
  policy_text: string;
  source_url: string;
  created_at?: string;
}

export interface Behavior {
  id?: number;
  lab: string;
  date: string;
  description: string;
  source_url: string;
  related_commitment_id?: number;
  created_at?: string;
}

export interface DiffResult {
  commitment: Commitment;
  behaviors: Behavior[];
  alignment: 'aligned' | 'partial' | 'violated' | 'unverified';
  gap_days: number;
  details: string;
}

export interface LabScore {
  lab: string;
  score: number;
  total_commitments: number;
  aligned: number;
  partial: number;
  violated: number;
  unverified: number;
}
