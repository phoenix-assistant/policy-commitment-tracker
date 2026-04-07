'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { formatDistanceToNow } from 'date-fns';
import { GitCompare, AlertTriangle, Plus, Minus, Filter } from 'lucide-react';

interface Diff {
  id: string;
  document_id: string;
  from_version_number: number;
  to_version_number: number;
  additions_count: number;
  deletions_count: number;
  significance_score: number;
  created_at: string;
}

function SignificanceBadge({ score }: { score: number }) {
  if (score >= 0.7) {
    return (
      <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-red-100 text-red-800">
        <AlertTriangle className="h-3 w-3 mr-1" />
        High
      </span>
    );
  }
  if (score >= 0.4) {
    return (
      <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
        Medium
      </span>
    );
  }
  return (
    <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-800">
      Low
    </span>
  );
}

export default function DiffsPage() {
  const [diffs, setDiffs] = useState<Diff[]>([]);
  const [loading, setLoading] = useState(true);
  const [minSignificance, setMinSignificance] = useState(0);

  useEffect(() => {
    fetch(`/api/v1/diffs?min_significance=${minSignificance}&limit=50`)
      .then((res) => res.json())
      .then((data) => {
        setDiffs(data.diffs || []);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  }, [minSignificance]);

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-3xl font-bold">Document Changes</h1>
        <div className="flex items-center space-x-2">
          <Filter className="h-4 w-4 text-gray-500" />
          <select
            value={minSignificance}
            onChange={(e) => setMinSignificance(parseFloat(e.target.value))}
            className="border border-gray-200 rounded-lg px-3 py-2 text-sm"
          >
            <option value={0}>All changes</option>
            <option value={0.4}>Medium & High</option>
            <option value={0.7}>High only</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="space-y-4">
          {Array.from({ length: 10 }).map((_, i) => (
            <div key={i} className="bg-gray-100 animate-pulse rounded-lg h-24" />
          ))}
        </div>
      ) : diffs.length === 0 ? (
        <div className="text-center py-12 text-gray-500 bg-white rounded-lg border border-gray-200">
          <GitCompare className="h-12 w-12 mx-auto mb-4 opacity-50" />
          <p>No changes detected matching your filter.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {diffs.map((diff) => (
            <Link
              key={diff.id}
              href={`/diffs/${diff.id}`}
              className="block bg-white rounded-lg border border-gray-200 p-6 hover:border-brand-500 hover:shadow-md transition-all"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  <GitCompare className="h-6 w-6 text-gray-400" />
                  <div>
                    <p className="font-medium text-lg">
                      Version {diff.from_version_number} → {diff.to_version_number}
                    </p>
                    <p className="text-sm text-gray-500">
                      {formatDistanceToNow(new Date(diff.created_at), {
                        addSuffix: true,
                      })}
                    </p>
                  </div>
                </div>
                <div className="flex items-center space-x-6">
                  <div className="flex items-center space-x-4 text-sm">
                    <span className="flex items-center text-green-600 font-medium">
                      <Plus className="h-4 w-4 mr-1" />
                      {diff.additions_count} additions
                    </span>
                    <span className="flex items-center text-red-600 font-medium">
                      <Minus className="h-4 w-4 mr-1" />
                      {diff.deletions_count} deletions
                    </span>
                  </div>
                  <SignificanceBadge score={diff.significance_score} />
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
