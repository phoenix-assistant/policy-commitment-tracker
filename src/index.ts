export { getDb, addCommitment, addBehavior, getCommitments, getBehaviors, getLabs } from './storage.js';
export { diffCommitments, textSimilarity } from './differ.js';
export { scorelab, scoreLabs } from './scorer.js';
export { createApp } from './dashboard.js';
export type { Commitment, Behavior, DiffResult, LabScore } from './models.js';
