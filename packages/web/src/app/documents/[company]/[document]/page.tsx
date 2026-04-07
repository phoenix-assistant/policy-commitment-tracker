'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { formatDistanceToNow, format } from 'date-fns';
import { ArrowLeft, History, ExternalLink, GitCompare } from 'lucide-react';

interface Version {
  id: string;
  version_number: number;
  content_hash: string;
  source: string;
  captured_at: string;
  text_preview: string | null;
}

interface Document {
  id: string;
  name: string;
  slug: string;
  url: string;
  document_type: string;
  company: {
    id: string;
    name: string;
    slug: string;
  };
  last_changed_at: string | null;
  version_count: number;
}

export default function DocumentPage() {
  const params = useParams();
  const companySlug = params.company as string;
  const documentSlug = params.document as string;

  const [document, setDocument] = useState<Document | null>(null);
  const [versions, setVersions] = useState<Version[]>([]);
  const [loading, setLoading] = useState(true);
  const [compareFrom, setCompareFrom] = useState<number | null>(null);
  const [compareTo, setCompareTo] = useState<number | null>(null);

  useEffect(() => {
    Promise.all([
      fetch(`/api/v1/documents/${companySlug}/${documentSlug}`).then((r) =>
        r.json()
      ),
      fetch(`/api/v1/documents/${companySlug}/${documentSlug}/versions`).then(
        (r) => r.json()
      ),
    ])
      .then(([docData, versionData]) => {
        setDocument(docData);
        setVersions(versionData.versions || []);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  }, [companySlug, documentSlug]);

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-64 mb-8" />
          <div className="space-y-4">
            {Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="h-20 bg-gray-100 rounded-lg" />
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (!document) {
    return (
      <div className="container mx-auto px-4 py-8">
        <p className="text-center text-gray-500">Document not found</p>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <Link
        href={`/companies/${companySlug}`}
        className="inline-flex items-center text-gray-600 hover:text-gray-900 mb-6"
      >
        <ArrowLeft className="h-4 w-4 mr-1" />
        Back to {document.company.name}
      </Link>

      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">{document.name}</h1>
        <p className="text-gray-500">
          {document.company.name} • {document.document_type.replace(/_/g, ' ')}
        </p>
        <a
          href={document.url}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center text-brand-600 hover:underline mt-2"
        >
          View original
          <ExternalLink className="h-4 w-4 ml-1" />
        </a>
      </div>

      {/* Compare selection */}
      {compareFrom && compareTo && compareFrom !== compareTo && (
        <div className="mb-6 p-4 bg-brand-50 rounded-lg flex items-center justify-between">
          <p>
            Comparing v{compareFrom} → v{compareTo}
          </p>
          <Link
            href={`/diffs/compare/${companySlug}/${documentSlug}?from=${compareFrom}&to=${compareTo}`}
            className="bg-brand-600 text-white px-4 py-2 rounded-lg hover:bg-brand-700 flex items-center"
          >
            <GitCompare className="h-4 w-4 mr-2" />
            View Diff
          </Link>
        </div>
      )}

      <h2 className="text-xl font-semibold mb-4 flex items-center">
        <History className="h-5 w-5 mr-2" />
        Version History ({versions.length})
      </h2>

      <div className="space-y-3">
        {versions.map((version) => (
          <div
            key={version.id}
            className="bg-white rounded-lg border border-gray-200 p-4 hover:border-gray-300 transition-all"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <input
                  type="checkbox"
                  checked={
                    compareFrom === version.version_number ||
                    compareTo === version.version_number
                  }
                  onChange={() => {
                    if (!compareFrom) {
                      setCompareFrom(version.version_number);
                    } else if (!compareTo) {
                      setCompareTo(version.version_number);
                    } else {
                      setCompareFrom(version.version_number);
                      setCompareTo(null);
                    }
                  }}
                  className="h-4 w-4"
                />
                <div>
                  <p className="font-medium">Version {version.version_number}</p>
                  <p className="text-sm text-gray-500">
                    {format(new Date(version.captured_at), 'PPP p')} •{' '}
                    Source: {version.source}
                  </p>
                </div>
              </div>
              <Link
                href={`/documents/${companySlug}/${documentSlug}/versions/${version.version_number}`}
                className="text-brand-600 hover:text-brand-700 text-sm"
              >
                View Full Text
              </Link>
            </div>
            {version.text_preview && (
              <p className="mt-3 text-sm text-gray-600 line-clamp-2 bg-gray-50 p-2 rounded">
                {version.text_preview}
              </p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
