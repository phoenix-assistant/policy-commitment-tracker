'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { Building2, FileText, ExternalLink } from 'lucide-react';

interface Company {
  id: string;
  name: string;
  slug: string;
  website: string;
  description: string | null;
  document_count: number;
}

export default function CompaniesPage() {
  const [companies, setCompanies] = useState<Company[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('/api/v1/companies')
      .then((res) => res.json())
      .then((data) => {
        setCompanies(data.companies || []);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8">Tracked Companies</h1>

      {loading ? (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {Array.from({ length: 9 }).map((_, i) => (
            <div key={i} className="bg-gray-100 animate-pulse rounded-lg h-48" />
          ))}
        </div>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {companies.map((company) => (
            <Link
              key={company.id}
              href={`/companies/${company.slug}`}
              className="bg-white rounded-lg border border-gray-200 p-6 hover:border-brand-500 hover:shadow-lg transition-all"
            >
              <div className="flex items-start justify-between">
                <div className="flex items-center space-x-3">
                  <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center">
                    <Building2 className="h-6 w-6 text-gray-400" />
                  </div>
                  <div>
                    <h2 className="text-lg font-semibold">{company.name}</h2>
                    <a
                      href={company.website}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-sm text-brand-600 hover:underline flex items-center"
                      onClick={(e) => e.stopPropagation()}
                    >
                      {new URL(company.website).hostname}
                      <ExternalLink className="h-3 w-3 ml-1" />
                    </a>
                  </div>
                </div>
              </div>
              {company.description && (
                <p className="mt-4 text-gray-600 text-sm line-clamp-2">
                  {company.description}
                </p>
              )}
              <div className="mt-4 pt-4 border-t border-gray-100 flex items-center text-sm text-gray-500">
                <FileText className="h-4 w-4 mr-1" />
                {company.document_count} documents tracked
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
