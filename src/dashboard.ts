import express from 'express';
import { getDb, getCommitments, getBehaviors, getLabs } from './storage.js';
import { diffCommitments } from './differ.js';
import { scoreLabs } from './scorer.js';

export function createApp(dbPath?: string) {
  const app = express();
  const db = getDb(dbPath);

  app.get('/', (_req, res) => {
    const labs = getLabs(db);
    const diffsByLab: Record<string, any> = {};
    labs.forEach(lab => {
      diffsByLab[lab] = diffCommitments(getCommitments(db, lab), getBehaviors(db, lab));
    });
    const scores = scoreLabs(diffsByLab);

    res.send(`<!DOCTYPE html><html><head><title>Policy Commitment Tracker</title>
<style>
body{font-family:system-ui;max-width:900px;margin:40px auto;padding:0 20px;background:#0d1117;color:#c9d1d9}
h1{color:#58a6ff}table{width:100%;border-collapse:collapse;margin:20px 0}
th,td{padding:10px 14px;text-align:left;border-bottom:1px solid #21262d}
th{background:#161b22;color:#8b949e}.score{font-size:1.4em;font-weight:bold}
.high{color:#3fb950}.mid{color:#d29922}.low{color:#f85149}
a{color:#58a6ff}
</style></head><body>
<h1>🔍 Policy Commitment Tracker</h1>
<table><tr><th>Lab</th><th>Score</th><th>Commitments</th><th>Aligned</th><th>Partial</th><th>Violated</th><th>Unverified</th></tr>
${scores.map(s => `<tr>
<td><a href="/lab/${encodeURIComponent(s.lab)}">${s.lab}</a></td>
<td class="score ${s.score >= 70 ? 'high' : s.score >= 40 ? 'mid' : 'low'}">${s.score}</td>
<td>${s.total_commitments}</td><td>${s.aligned}</td><td>${s.partial}</td><td>${s.violated}</td><td>${s.unverified}</td>
</tr>`).join('')}
</table></body></html>`);
  });

  app.get('/lab/:lab', (req, res) => {
    const lab = req.params.lab;
    const diffs = diffCommitments(getCommitments(db, lab), getBehaviors(db, lab));
    res.send(`<!DOCTYPE html><html><head><title>${lab} - Policy Tracker</title>
<style>
body{font-family:system-ui;max-width:900px;margin:40px auto;padding:0 20px;background:#0d1117;color:#c9d1d9}
h1{color:#58a6ff}h2{color:#8b949e}.card{background:#161b22;border:1px solid #21262d;border-radius:8px;padding:16px;margin:16px 0}
.aligned{border-left:4px solid #3fb950}.partial{border-left:4px solid #d29922}
.violated{border-left:4px solid #f85149}.unverified{border-left:4px solid #8b949e}
a{color:#58a6ff}small{color:#8b949e}
</style></head><body>
<a href="/">← Back</a><h1>${lab}</h1>
${diffs.map(d => `<div class="card ${d.alignment}">
<h2>${d.alignment.toUpperCase()} ${d.gap_days >= 0 ? `(${d.gap_days} day gap)` : ''}</h2>
<p><strong>Commitment (${d.commitment.date}):</strong> ${d.commitment.policy_text}</p>
${d.behaviors.map(b => `<p><strong>Behavior (${b.date}):</strong> ${b.description}</p>`).join('')}
<small>${d.details}</small>
</div>`).join('')}
</body></html>`);
  });

  app.get('/api/scores', (_req, res) => {
    const labs = getLabs(db);
    const diffsByLab: Record<string, any> = {};
    labs.forEach(lab => { diffsByLab[lab] = diffCommitments(getCommitments(db, lab), getBehaviors(db, lab)); });
    res.json(scoreLabs(diffsByLab));
  });

  return app;
}

if (require.main === module) {
  const port = parseInt(process.env.PORT || '3847');
  createApp().listen(port, () => console.log(`Policy Tracker dashboard: http://localhost:${port}`));
}
