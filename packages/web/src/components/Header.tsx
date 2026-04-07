'use client';

import Link from 'next/link';
import { FileText, GitCompare, Bell, Github } from 'lucide-react';

export function Header() {
  return (
    <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <Link href="/" className="flex items-center space-x-2">
            <FileText className="h-6 w-6 text-brand-600" />
            <span className="font-semibold text-lg">Policy Tracker</span>
          </Link>

          <nav className="flex items-center space-x-6">
            <Link
              href="/companies"
              className="text-gray-600 hover:text-gray-900 flex items-center space-x-1"
            >
              <span>Companies</span>
            </Link>
            <Link
              href="/documents"
              className="text-gray-600 hover:text-gray-900 flex items-center space-x-1"
            >
              <span>Documents</span>
            </Link>
            <Link
              href="/diffs"
              className="text-gray-600 hover:text-gray-900 flex items-center space-x-1"
            >
              <GitCompare className="h-4 w-4" />
              <span>Diffs</span>
            </Link>
            <Link
              href="/commitments"
              className="text-gray-600 hover:text-gray-900"
            >
              <span>Commitments</span>
            </Link>
            <Link
              href="/alerts"
              className="text-gray-600 hover:text-gray-900 flex items-center space-x-1"
            >
              <Bell className="h-4 w-4" />
              <span>Alerts</span>
            </Link>
            <a
              href="https://github.com/phoenix-assistant/policy-commitment-tracker"
              target="_blank"
              rel="noopener noreferrer"
              className="text-gray-600 hover:text-gray-900"
            >
              <Github className="h-5 w-5" />
            </a>
          </nav>
        </div>
      </div>
    </header>
  );
}
