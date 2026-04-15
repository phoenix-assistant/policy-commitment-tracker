import { Commitment, Behavior, DiffResult } from './models.js';
import * as Diff from 'diff';

export function diffCommitments(commitments: Commitment[], behaviors: Behavior[]): DiffResult[] {
  return commitments.map(c => {
    const related = behaviors.filter(b =>
      b.related_commitment_id === c.id ||
      (b.lab === c.lab && textSimilarity(c.policy_text, b.description) > 0.3)
    );

    let alignment: DiffResult['alignment'] = 'unverified';
    let details = '';

    if (related.length === 0) {
      alignment = 'unverified';
      details = 'No observed behaviors match this commitment.';
    } else {
      const bestMatch = related.reduce((best, b) => {
        const sim = textSimilarity(c.policy_text, b.description);
        return sim > best.sim ? { b, sim } : best;
      }, { b: related[0], sim: 0 });

      if (bestMatch.sim > 0.7) {
        alignment = 'aligned';
        details = 'Behavior closely matches commitment.';
      } else if (bestMatch.sim > 0.4) {
        alignment = 'partial';
        details = 'Behavior partially matches commitment.';
      } else {
        alignment = 'violated';
        details = 'Behavior diverges from commitment.';
      }

      const textDiff = Diff.diffWords(c.policy_text, bestMatch.b.description);
      const changes = textDiff.filter(p => p.added || p.removed);
      if (changes.length > 0) {
        details += ` ${changes.length} text differences found.`;
      }
    }

    const gap_days = related.length > 0
      ? Math.abs(daysBetween(c.date, related[0].date))
      : -1;

    return { commitment: c, behaviors: related, alignment, gap_days, details };
  });
}

function daysBetween(a: string, b: string): number {
  const da = new Date(a).getTime();
  const db = new Date(b).getTime();
  return Math.round((db - da) / (1000 * 60 * 60 * 24));
}

export function textSimilarity(a: string, b: string): number {
  const wordsA = new Set(a.toLowerCase().split(/\W+/).filter(Boolean));
  const wordsB = new Set(b.toLowerCase().split(/\W+/).filter(Boolean));
  const intersection = [...wordsA].filter(w => wordsB.has(w)).length;
  const union = new Set([...wordsA, ...wordsB]).size;
  return union === 0 ? 0 : intersection / union;
}
