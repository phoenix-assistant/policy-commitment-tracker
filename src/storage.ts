import Database from 'better-sqlite3';
import path from 'path';
import os from 'os';
import fs from 'fs';
import { Commitment, Behavior } from './models.js';

const DB_PATH = process.env.PCT_DB || path.join(os.homedir(), '.policy-tracker', 'data.db');

export function getDb(dbPath?: string): Database.Database {
  const p = dbPath || DB_PATH;
  fs.mkdirSync(path.dirname(p), { recursive: true });
  const db = new Database(p);
  db.pragma('journal_mode = WAL');
  migrate(db);
  return db;
}

function migrate(db: Database.Database) {
  db.exec(`
    CREATE TABLE IF NOT EXISTS commitments (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      lab TEXT NOT NULL,
      date TEXT NOT NULL,
      policy_text TEXT NOT NULL,
      source_url TEXT NOT NULL DEFAULT '',
      created_at TEXT DEFAULT (datetime('now'))
    );
    CREATE TABLE IF NOT EXISTS behaviors (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      lab TEXT NOT NULL,
      date TEXT NOT NULL,
      description TEXT NOT NULL,
      source_url TEXT NOT NULL DEFAULT '',
      related_commitment_id INTEGER,
      created_at TEXT DEFAULT (datetime('now')),
      FOREIGN KEY (related_commitment_id) REFERENCES commitments(id)
    );
  `);
}

export function addCommitment(db: Database.Database, c: Omit<Commitment, 'id' | 'created_at'>): number {
  const stmt = db.prepare('INSERT INTO commitments (lab, date, policy_text, source_url) VALUES (?, ?, ?, ?)');
  return Number(stmt.run(c.lab, c.date, c.policy_text, c.source_url || '').lastInsertRowid);
}

export function addBehavior(db: Database.Database, b: Omit<Behavior, 'id' | 'created_at'>): number {
  const stmt = db.prepare('INSERT INTO behaviors (lab, date, description, source_url, related_commitment_id) VALUES (?, ?, ?, ?, ?)');
  return Number(stmt.run(b.lab, b.date, b.description, b.source_url || '', b.related_commitment_id || null).lastInsertRowid);
}

export function getCommitments(db: Database.Database, lab?: string): Commitment[] {
  if (lab) return db.prepare('SELECT * FROM commitments WHERE lab = ? ORDER BY date').all(lab) as Commitment[];
  return db.prepare('SELECT * FROM commitments ORDER BY lab, date').all() as Commitment[];
}

export function getBehaviors(db: Database.Database, lab?: string): Behavior[] {
  if (lab) return db.prepare('SELECT * FROM behaviors WHERE lab = ? ORDER BY date').all(lab) as Behavior[];
  return db.prepare('SELECT * FROM behaviors ORDER BY lab, date').all() as Behavior[];
}

export function getLabs(db: Database.Database): string[] {
  const rows = db.prepare('SELECT DISTINCT lab FROM commitments UNION SELECT DISTINCT lab FROM behaviors').all() as { lab: string }[];
  return rows.map(r => r.lab);
}
