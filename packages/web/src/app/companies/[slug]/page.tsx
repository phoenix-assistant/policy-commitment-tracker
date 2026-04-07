'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { formatDistanceToNow } from 'date-fns';
import { ArrowLeft, FileText, History, ExternalLink } from 'lucide-react';

interface Document {
  id: string;
  name: string;
  slug: string;
  url: string;
  document_type: string;
  last_changed_at: string | null;
}

interface Company {
  id: string;
  name: string;
  slug: string;
}

export default function CompanyPage() {
  const params = useParams();
  const slug = params.slug as string;

  const [company, setCompany] = useState<Company | null>(null);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`/api/v1/companies/${slug}/documents`)
      .then((res) => res.json())
      .then((data) => {
        setCompany(data.company);
        setDocuments(data.documents || []);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  }, [slug]);

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-48 mb-8" />
          <div className="space-y-4">
            {Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="h-24 bg-gray-100 rounded-lg" />
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (!company) {
    return (
      <div className="container mx-auto px-4 py-8">
        <p className="text-center text-gray-500">Company not found</p>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <Link
        href="/companies"
        className="inline-flex items-center text-gray-600 hover:text-gray-900 mb-6"
      >
        <ArrowLeft className="h-4 w-4 mr-1" />
        Back to Companies
      </Link>

      <h1 className="text-3xl font-bold mb-8">{company.name}</h1>

      <h2 className="text-xl font-semibold mb-4">
        Documents ({documents.length})
      </h2>

      <div className="space-y-4">
        {documents.map((doc) => (
          <Link
            key={doc.id}
            href={`/documents/${company.slug}/${doc.slug}`}
            className="block bg-white rounded-lg border border-gray-200 p-4 hover:border-brand-500 transition-all"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <FileText className="h-5 w-5 text-gray-400" />
                <div>
                  <h3 className="font-medium">{doc.name}</h3>
                  <p className="text-sm text-gray-500">
                    Type: {doc.document_type.replace(/_/g, ' ')}
                  </p>
                </div>
              </div>
              <div className="flex items-center space-x-4">
                {doc.last_changed_at && (
                  <div className="text-sm text-gray-500 flex items-center">
                    <History className="h-4 w-4 mr-1" />
                    Changed{' '}
                    {formatDistanceToNow(new Date(doc.last_changed_at), {
                      addSuffix: true,
                    })}
                  </div>
                )}
                <a
                  href={doc.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-brand-600 hover:text-brand-700"
                  onClick={(e) => e.stopPropagation()}
                >
                  <ExternalLink className="h-4 w-4" />
                </a>
              </div>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
