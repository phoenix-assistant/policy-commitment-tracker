'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { formatDistanceToNow } from 'date-fns';
import { FileText, History, Filter, Building2 } from 'lucide-react';

interface Document {
  id: string;
  name: string;
  slug: string;
  url: string;
  document_type: string;
  company_name: string;
  company_slug: string;
  last_changed_at: string | null;
  version_count: number;
}

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [documentType, setDocumentType] = useState<string>('');

  useEffect(() => {
    const params = new URLSearchParams();
    if (documentType) params.set('document_type', documentType);
    params.set('limit', '100');

    fetch(`/api/v1/documents?${params}`)
      .then((res) => res.json())
      .then((data) => {
        setDocuments(data.documents || []);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  }, [documentType]);

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-3xl font-bold">Documents</h1>
        <div className="flex items-center space-x-2">
          <Filter className="h-4 w-4 text-gray-500" />
          <select
            value={documentType}
            onChange={(e) => setDocumentType(e.target.value)}
            className="border border-gray-200 rounded-lg px-3 py-2 text-sm"
          >
            <option value="">All Types</option>
            <option value="safety_policy">Safety Policy</option>
            <option value="rsp">RSP</option>
            <option value="terms_of_service">Terms of Service</option>
            <option value="charter">Charter</option>
            <option value="ai_principles">AI Principles</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="space-y-4">
          {Array.from({ length: 10 }).map((_, i) => (
            <div key={i} className="bg-gray-100 animate-pulse rounded-lg h-24" />
          ))}
        </div>
      ) : documents.length === 0 ? (
        <div className="text-center py-12 text-gray-500 bg-white rounded-lg border border-gray-200">
          <FileText className="h-12 w-12 mx-auto mb-4 opacity-50" />
          <p>No documents found.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {documents.map((doc) => (
            <Link
              key={doc.id}
              href={`/documents/${doc.company_slug}/${doc.slug}`}
              className="block bg-white rounded-lg border border-gray-200 p-4 hover:border-brand-500 transition-all"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  <FileText className="h-5 w-5 text-gray-400" />
                  <div>
                    <h3 className="font-medium">{doc.name}</h3>
                    <p className="text-sm text-gray-500 flex items-center">
                      <Building2 className="h-3 w-3 mr-1" />
                      {doc.company_name} • {doc.document_type.replace(/_/g, ' ')}
                    </p>
                  </div>
                </div>
                <div className="flex items-center space-x-4 text-sm text-gray-500">
                  <span className="flex items-center">
                    <History className="h-4 w-4 mr-1" />
                    {doc.version_count} versions
                  </span>
                  {doc.last_changed_at && (
                    <span>
                      Changed{' '}
                      {formatDistanceToNow(new Date(doc.last_changed_at), {
                        addSuffix: true,
                      })}
                    </span>
                  )}
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
