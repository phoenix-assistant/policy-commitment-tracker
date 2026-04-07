'use client';

import { useMemo } from 'react';
import dynamic from 'next/dynamic';

const MonacoDiffEditor = dynamic(
  () => import('@monaco-editor/react').then((mod) => mod.DiffEditor),
  { ssr: false }
);

interface DiffBlock {
  change_type: 'added' | 'removed' | 'modified' | 'unchanged';
  old_text: string | null;
  new_text: string | null;
  similarity?: number;
}

interface DiffViewerProps {
  oldText: string;
  newText: string;
  oldLabel?: string;
  newLabel?: string;
  diffBlocks?: DiffBlock[];
}

export function DiffViewer({
  oldText,
  newText,
  oldLabel = 'Previous Version',
  newLabel = 'Current Version',
  diffBlocks,
}: DiffViewerProps) {
  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden">
      <div className="bg-gray-50 px-4 py-2 border-b border-gray-200 flex justify-between text-sm text-gray-600">
        <span>{oldLabel}</span>
        <span>{newLabel}</span>
      </div>
      <MonacoDiffEditor
        height="600px"
        original={oldText}
        modified={newText}
        language="markdown"
        options={{
          readOnly: true,
          renderSideBySide: true,
          minimap: { enabled: false },
          scrollBeyondLastLine: false,
          wordWrap: 'on',
          diffWordWrap: 'on',
        }}
        theme="vs-light"
      />
    </div>
  );
}

export function SimpleDiffViewer({ diffBlocks }: { diffBlocks: DiffBlock[] }) {
  const renderedBlocks = useMemo(() => {
    return diffBlocks.map((block, index) => {
      const baseClasses = 'p-4 my-2 rounded-lg font-mono text-sm whitespace-pre-wrap';

      switch (block.change_type) {
        case 'added':
          return (
            <div key={index} className={`${baseClasses} diff-added`}>
              <span className="text-green-700 font-semibold">+ Added:</span>
              <div className="mt-2">{block.new_text}</div>
            </div>
          );
        case 'removed':
          return (
            <div key={index} className={`${baseClasses} diff-removed`}>
              <span className="text-red-700 font-semibold">- Removed:</span>
              <div className="mt-2">{block.old_text}</div>
            </div>
          );
        case 'modified':
          return (
            <div key={index} className={`${baseClasses} diff-modified`}>
              <span className="text-yellow-700 font-semibold">
                ~ Modified ({Math.round((block.similarity || 0) * 100)}% similar):
              </span>
              <div className="mt-2 p-2 bg-red-50 rounded">
                <span className="text-red-600 text-xs">Was:</span>
                <div>{block.old_text}</div>
              </div>
              <div className="mt-2 p-2 bg-green-50 rounded">
                <span className="text-green-600 text-xs">Now:</span>
                <div>{block.new_text}</div>
              </div>
            </div>
          );
        default:
          return null; // Don't show unchanged blocks
      }
    });
  }, [diffBlocks]);

  return <div className="space-y-2">{renderedBlocks}</div>;
}
