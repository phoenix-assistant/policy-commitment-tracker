'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { format } from 'date-fns';
import { ArrowLeft, Plus, Minus, AlertTriangle } from 'lucide-react';
import { DiffViewer, SimpleDiffViewer } from '@/components/DiffViewer';

interface DiffBlock {
  change_type: 'added' | 'removed' | 'modified' | 'unchanged';
  old_text: string | null;
  new_text: string | null;
  similarity?: number;
}

interface DiffDetail {
  id: string;
  document_id: string;
  from_version: {
    id: string;
    version_number: number;
    captured_at: string;
  };
  to_version: {
    id: string;
    version_number: number;
    captured_at: string;
  };
  diff_text: string;
  diff_json: {
    blocks: DiffBlock[];
    additions_count: number;
    deletions_count: number;
    modifications_count: number;
    significance_score: number;
  };
  additions_count: number;
  deletions_count: number;
  changes_summary: string | null;
  significance_score: number;
  created_at: string;
}

function SignificanceBadge({ score }: { score: number }) {
  if (score >= 0.7) {
    return (
      <div className="flex items-center text-red-700 bg-red-100 px-3 py-1.5 rounded-lg">
        <AlertTriangle className="h-4 w-4 mr-2" />
        <span className="font-medium">High significance change ({Math.round(score * 100)}%)</span>
      </div>
    );
  }
  if (score >= 0.4) {
    return (
      <div className="flex items-center text-yellow-700 bg-yellow-100 px-3 py-1.5 rounded-lg">
        <span className="font-medium">Medium significance ({Math.round(score * 100)}%)</span>
      </div>
    );
  }
  return (
    <div className="flex items-center text-gray-700 bg-gray-100 px-3 py-1.5 rounded-lg">
      <span className="font-medium">Low significance ({Math.round(score * 100)}%)</span>
    </div>
  );
}

export default function DiffDetailPage() {
  const params = useParams();
  const id = params.id as string;

  const [diff, setDiff] = useState<DiffDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [viewMode, setViewMode] = useState<'simple' | 'monaco'>('simple');
  const [oldText, setOldText] = useState('');
  const [newText, setNewText] = useState('');

  useEffect(() => {
    fetch(`/api/v1/diffs/${id}`)
      .then((res) => res.json())
      .then((data) => {
        setDiff(data);
        setLoading(false);

        // Extract full text from blocks for Monaco viewer
        const blocks = data.diff_json?.blocks || [];
        let old = '';
        let newT = '';
        blocks.forEach((b: DiffBlock) => {
          if (b.old_text) old += b.old_text + '\n\n';
          if (b.new_text) newT += b.new_text + '\n\n';
        });
        setOldText(old);
        setNewText(newT);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  }, [id]);

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-64 mb-8" />
          <div className="h-96 bg-gray-100 rounded-lg" />
        </div>
      </div>
    );
  }

  if (!diff) {
    return (
      <div className="container mx-auto px-4 py-8">
        <p className="text-center text-gray-500">Diff not found</p>
      </div>
    );
  }

  const blocks = diff.diff_json?.blocks || [];
  const changedBlocks = blocks.filter(b => b.change_type !== 'unchanged');

  return (
    <div className="container mx-auto px-4 py-8">
      <Link
        href="/diffs"
        className="inline-flex items-center text-gray-600 hover:text-gray-900 mb-6"
      >
        <ArrowLeft className="h-4 w-4 mr-1" />
        Back to Changes
      </Link>

      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-4">
          Version {diff.from_version.version_number} → {diff.to_version.version_number}
        </h1>

        <div className="flex flex-wrap items-center gap-4 mb-4">
          <SignificanceBadge score={diff.significance_score} />
          <div className="flex items-center space-x-4 text-sm">
            <span className="flex items-center text-green-600">
              <Plus className="h-4 w-4 mr-1" />
              {diff.additions_count} additions
            </span>
            <span className="flex items-center text-red-600">
              <Minus className="h-4 w-4 mr-1" />
              {diff.deletions_count} deletions
            </span>
          </div>
        </div>

        <div className="text-sm text-gray-500">
          <p>
            From: {format(new Date(diff.from_version.captured_at), 'PPP p')}
          </p>
          <p>
            To: {format(new Date(diff.to_version.captured_at), 'PPP p')}
          </p>
        </div>
      </div>

      {/* View mode toggle */}
      <div className="mb-4 flex space-x-2">
        <button
          onClick={() => setViewMode('simple')}
          className={`px-4 py-2 rounded-lg text-sm font-medium ${
            viewMode === 'simple'
              ? 'bg-brand-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          }`}
        >
          Simple View
        </button>
        <button
          onClick={() => setViewMode('monaco')}
          className={`px-4 py-2 rounded-lg text-sm font-medium ${
            viewMode === 'monaco'
              ? 'bg-brand-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          }`}
        >
          Side-by-Side
        </button>
      </div>

      {viewMode === 'simple' ? (
        <SimpleDiffViewer diffBlocks={changedBlocks} />
      ) : (
        <DiffViewer
          oldText={oldText}
          newText={newText}
          oldLabel={`Version ${diff.from_version.version_number}`}
          newLabel={`Version ${diff.to_version.version_number}`}
        />
      )}
    </div>
  );
}
