'use client';

import { useEffect, useState } from 'react';
import { Building2, FileText, History, Target } from 'lucide-react';

interface StatsData {
  companies: number;
  documents: number;
  versions: number;
  commitments: number;
}

export function Stats() {
  const [stats, setStats] = useState<StatsData | null>(null);

  useEffect(() => {
    fetch('/api/v1/stats')
      .then((res) => res.json())
      .then(setStats)
      .catch(console.error);
  }, []);

  const items = [
    {
      label: 'Companies',
      value: stats?.companies ?? '-',
      icon: Building2,
      color: 'text-blue-600',
    },
    {
      label: 'Documents',
      value: stats?.documents ?? '-',
      icon: FileText,
      color: 'text-green-600',
    },
    {
      label: 'Versions',
      value: stats?.versions ?? '-',
      icon: History,
      color: 'text-purple-600',
    },
    {
      label: 'Commitments',
      value: stats?.commitments ?? '-',
      icon: Target,
      color: 'text-orange-600',
    },
  ];

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-12">
      {items.map((item) => (
        <div
          key={item.label}
          className="bg-white rounded-lg border border-gray-200 p-6"
        >
          <div className="flex items-center space-x-3">
            <item.icon className={`h-8 w-8 ${item.color}`} />
            <div>
              <p className="text-2xl font-bold">{item.value}</p>
              <p className="text-gray-500 text-sm">{item.label}</p>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
