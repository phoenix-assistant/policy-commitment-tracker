import { describe, it, expect } from 'vitest';
import { diffCommitments, textSimilarity } from '../src/differ.js';
import { Commitment, Behavior } from '../src/models.js';

describe('textSimilarity', () => {
  it('returns 1 for identical strings', () => {
    expect(textSimilarity('hello world', 'hello world')).toBe(1);
  });

  it('returns 0 for completely different strings', () => {
    expect(textSimilarity('hello world', 'xyz abc')).toBe(0);
  });

  it('returns partial similarity for overlapping words', () => {
    const sim = textSimilarity('we will not deploy weapons', 'we deployed weapons today');
    expect(sim).toBeGreaterThan(0.2);
    expect(sim).toBeLessThan(0.8);
  });
});

describe('diffCommitments', () => {
  it('marks unmatched commitments as unverified', () => {
    const commitments: Commitment[] = [
      { id: 1, lab: 'openai', date: '2024-01-01', policy_text: 'We will publish safety reports', source_url: '' }
    ];
    const result = diffCommitments(commitments, []);
    expect(result).toHaveLength(1);
    expect(result[0].alignment).toBe('unverified');
  });

  it('marks matching behavior as aligned', () => {
    const commitments: Commitment[] = [
      { id: 1, lab: 'openai', date: '2024-01-01', policy_text: 'publish detailed safety reports quarterly', source_url: '' }
    ];
    const behaviors: Behavior[] = [
      { id: 1, lab: 'openai', date: '2024-03-01', description: 'publish detailed safety reports quarterly', source_url: '' }
    ];
    const result = diffCommitments(commitments, behaviors);
    expect(result[0].alignment).toBe('aligned');
    expect(result[0].gap_days).toBe(60);
  });

  it('marks divergent behavior as violated', () => {
    const commitments: Commitment[] = [
      { id: 1, lab: 'testlab', date: '2024-01-01', policy_text: 'open source all models fully', source_url: '' }
    ];
    const behaviors: Behavior[] = [
      { id: 1, lab: 'testlab', date: '2024-06-01', description: 'proprietary closed API subscription service', source_url: '', related_commitment_id: 1 }
    ];
    const result = diffCommitments(commitments, behaviors);
    expect(['violated', 'partial']).toContain(result[0].alignment);
  });
});
