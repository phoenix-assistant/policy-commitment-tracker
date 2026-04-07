'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { Building2, FileText } from 'lucide-react';

interface Company {
  id: string;
  name: string;
  slug: string;
  website: string;
  document_count: number;
}

export function CompanyGrid() {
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

  if (loading) {
    return (
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
        {Array.from({ length: 10 }).map((_, i) => (
          <div
            key={i}
            className="bg-gray-100 animate-pulse rounded-lg h-32"
          />
        ))}
      </div>
    );
  }

  if (companies.length === 0) {
    return (
      <div className="text-center py-12 text-gray-500">
        <Building2 className="h-12 w-12 mx-auto mb-4 opacity-50" />
        <p>No companies tracked yet. Run the scraper to get started.</p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
      {companies.map((company) => (
        <Link
          key={company.id}
          href={`/companies/${company.slug}`}
          className="bg-white rounded-lg border border-gray-200 p-4 hover:border-brand-500 hover:shadow-md transition-all"
        >
          <div className="flex flex-col items-center text-center">
            <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center mb-3">
              <Building2 className="h-6 w-6 text-gray-400" />
            </div>
            <h3 className="font-medium text-gray-900">{company.name}</h3>
            <p className="text-sm text-gray-500 flex items-center mt-1">
              <FileText className="h-3 w-3 mr-1" />
              {company.document_count} docs
            </p>
          </div>
        </Link>
      ))}
    </div>
  );
}
