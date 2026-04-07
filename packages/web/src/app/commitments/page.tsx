'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { formatDistanceToNow } from 'date-fns';
import { Target, Filter, Check, X, Clock } from 'lucide-react';

interface Commitment {
  id: string;
  text: string;
  normalized_text: string;
  commitment_type: string;
  category: string;
  status: string;
  confidence_score: number;
  deadline: string | null;
  company_name: string | null;
  document_name: string | null;
  created_at: string;
}

function StatusBadge({ status }: { status: string }) {
  switch (status) {
    case 'active':
      return (
        <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
          <Clock className="h-3 w-3 mr-1" />
          Active
        </span>
      );
    case 'fulfilled':
      return (
        <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
          <Check className="h-3 w-3 mr-1" />
          Fulfilled
        </span>
      );
    case 'broken':
      return (
        <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-red-100 text-red-800">
          <X className="h-3 w-3 mr-1" />
          Broken
        </span>
      );
    default:
      return (
        <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-800">
          {status}
        </span>
      );
  }
}

export default function CommitmentsPage() {
  const [commitments, setCommitments] = useState<Commitment[]>([]);
  const [loading, setLoading] = useState(true);
  const [category, setCategory] = useState<string>('');
  const [status, setStatus] = useState<string>('');

  useEffect(() => {
    const params = new URLSearchParams();
    if (category) params.set('category', category);
    if (status) params.set('status', status);
    params.set('limit', '50');

    fetch(`/api/v1/commitments?${params}`)
      .then((res) => res.json())
      .then((data) => {
        setCommitments(data.commitments || []);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  }, [category, status]);

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-3xl font-bold">Commitments</h1>
        <div className="flex items-center space-x-4">
          <Filter className="h-4 w-4 text-gray-500" />
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="border border-gray-200 rounded-lg px-3 py-2 text-sm"
          >
            <option value="">All Categories</option>
            <option value="safety">Safety</option>
            <option value="deployment">Deployment</option>
            <option value="research">Research</option>
            <option value="transparency">Transparency</option>
            <option value="governance">Governance</option>
          </select>
          <select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            className="border border-gray-200 rounded-lg px-3 py-2 text-sm"
          >
            <option value="">All Statuses</option>
            <option value="active">Active</option>
            <option value="fulfilled">Fulfilled</option>
            <option value="broken">Broken</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="space-y-4">
          {Array.from({ length: 10 }).map((_, i) => (
            <div key={i} className="bg-gray-100 animate-pulse rounded-lg h-32" />
          ))}
        </div>
      ) : commitments.length === 0 ? (
        <div className="text-center py-12 text-gray-500 bg-white rounded-lg border border-gray-200">
          <Target className="h-12 w-12 mx-auto mb-4 opacity-50" />
          <p>No commitments found matching your filters.</p>
          <p className="text-sm mt-2">
            Commitments are extracted from documents using NLP.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {commitments.map((commitment) => (
            <Link
              key={commitment.id}
              href={`/commitments/${commitment.id}`}
              className="block bg-white rounded-lg border border-gray-200 p-6 hover:border-brand-500 transition-all"
            >
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center space-x-2">
                  {commitment.company_name && (
                    <span className="text-sm font-medium text-gray-600">
                      {commitment.company_name}
                    </span>
                  )}
                  <span className="text-gray-300">•</span>
                  <span className="text-sm text-gray-500">
                    {commitment.commitment_type.replace(/_/g, ' ')}
                  </span>
                </div>
                <StatusBadge status={commitment.status} />
              </div>

              <p className="text-gray-900 mb-4 line-clamp-3">{commitment.text}</p>

              <div className="flex items-center justify-between text-sm text-gray-500">
                <div className="flex items-center space-x-4">
                  <span className="bg-gray-100 px-2 py-1 rounded">
                    {commitment.category}
                  </span>
                  <span>
                    Confidence: {Math.round(commitment.confidence_score * 100)}%
                  </span>
                </div>
                {commitment.deadline && (
                  <span>Deadline: {new Date(commitment.deadline).toLocaleDateString()}</span>
                )}
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
