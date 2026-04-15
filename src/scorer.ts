import { DiffResult, LabScore } from './models.js';

const WEIGHTS = { aligned: 100, partial: 50, violated: 0, unverified: 50 };

export function scorelab(diffs: DiffResult[]): number {
  if (diffs.length === 0) return 100;
  const total = diffs.reduce((sum, d) => sum + WEIGHTS[d.alignment], 0);
  return Math.round(total / diffs.length);
}

export function scoreLabs(diffsByLab: Record<string, DiffResult[]>): LabScore[] {
  return Object.entries(diffsByLab).map(([lab, diffs]) => ({
    lab,
    score: scorelab(diffs),
    total_commitments: diffs.length,
    aligned: diffs.filter(d => d.alignment === 'aligned').length,
    partial: diffs.filter(d => d.alignment === 'partial').length,
    violated: diffs.filter(d => d.alignment === 'violated').length,
    unverified: diffs.filter(d => d.alignment === 'unverified').length,
  }));
}
