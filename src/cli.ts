#!/usr/bin/env node
import { Command } from 'commander';
import { getDb, addCommitment, addBehavior, getCommitments, getBehaviors, getLabs } from './storage.js';
import { diffCommitments } from './differ.js';
import { scorelab, scoreLabs } from './scorer.js';

const program = new Command();
const db = getDb();

program.name('policy-track').description('Track AI lab policy commitments vs actual behavior').version('1.0.0');

const add = program.command('add');

add.command('commitment')
  .requiredOption('--lab <lab>', 'AI lab name')
  .requiredOption('--date <date>', 'Date of commitment (YYYY-MM-DD)')
  .requiredOption('--text <text>', 'Policy commitment text')
  .option('--url <url>', 'Source URL')
  .action((opts) => {
    const id = addCommitment(db, { lab: opts.lab, date: opts.date, policy_text: opts.text, source_url: opts.url || '' });
    console.log(`✓ Commitment #${id} added for ${opts.lab}`);
  });

add.command('behavior')
  .requiredOption('--lab <lab>', 'AI lab name')
  .requiredOption('--date <date>', 'Date of behavior (YYYY-MM-DD)')
  .requiredOption('--text <text>', 'Behavior description')
  .option('--url <url>', 'Source URL')
  .option('--commitment-id <id>', 'Related commitment ID')
  .action((opts) => {
    const id = addBehavior(db, { lab: opts.lab, date: opts.date, description: opts.text, source_url: opts.url || '', related_commitment_id: opts.commitmentId ? parseInt(opts.commitmentId) : undefined });
    console.log(`✓ Behavior #${id} added for ${opts.lab}`);
  });

program.command('diff')
  .option('--lab <lab>', 'Filter by lab')
  .action((opts) => {
    const labs = opts.lab ? [opts.lab] : getLabs(db);
    labs.forEach(lab => {
      const diffs = diffCommitments(getCommitments(db, lab), getBehaviors(db, lab));
      console.log(`\n═══ ${lab} ═══`);
      if (diffs.length === 0) { console.log('  No commitments found.'); return; }
      diffs.forEach(d => {
        const icon = { aligned: '✅', partial: '⚠️', violated: '❌', unverified: '❓' }[d.alignment];
        console.log(`  ${icon} [${d.alignment.toUpperCase()}] ${d.commitment.policy_text.slice(0, 80)}`);
        console.log(`     Committed: ${d.commitment.date} | Gap: ${d.gap_days >= 0 ? d.gap_days + ' days' : 'N/A'}`);
        console.log(`     ${d.details}`);
      });
    });
  });

program.command('score')
  .option('--lab <lab>', 'Filter by lab')
  .action((opts) => {
    const labs = opts.lab ? [opts.lab] : getLabs(db);
    const diffsByLab: Record<string, any> = {};
    labs.forEach(lab => { diffsByLab[lab] = diffCommitments(getCommitments(db, lab), getBehaviors(db, lab)); });
    const scores = scoreLabs(diffsByLab);
    console.log('\n📊 Adherence Scores\n');
    scores.forEach(s => {
      const bar = '█'.repeat(Math.round(s.score / 5)) + '░'.repeat(20 - Math.round(s.score / 5));
      console.log(`  ${s.lab.padEnd(20)} ${bar} ${s.score}/100  (${s.aligned}✅ ${s.partial}⚠️ ${s.violated}❌ ${s.unverified}❓)`);
    });
  });

program.command('list')
  .option('--lab <lab>', 'Filter by lab')
  .action((opts) => {
    const commitments = getCommitments(db, opts.lab);
    console.log(`\n${commitments.length} commitments:\n`);
    commitments.forEach(c => console.log(`  #${c.id} [${c.lab}] ${c.date}: ${c.policy_text.slice(0, 80)}`));
  });

program.parse();
