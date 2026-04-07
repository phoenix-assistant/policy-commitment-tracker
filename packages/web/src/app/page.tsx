import { CompanyGrid } from '@/components/CompanyGrid';
import { RecentChanges } from '@/components/RecentChanges';
import { Stats } from '@/components/Stats';

export default function Home() {
  return (
    <div className="container mx-auto px-4 py-8">
      <section className="mb-12 text-center">
        <h1 className="text-4xl font-bold mb-4">Policy Commitment Tracker</h1>
        <p className="text-xl text-gray-600 max-w-2xl mx-auto">
          Track what AI companies promise vs. what they deliver. 
          Git-style diffs for policy documents.
        </p>
      </section>

      <Stats />

      <section className="mb-12">
        <h2 className="text-2xl font-semibold mb-6">Recent Changes</h2>
        <RecentChanges />
      </section>

      <section>
        <h2 className="text-2xl font-semibold mb-6">Companies We Track</h2>
        <CompanyGrid />
      </section>
    </div>
  );
}
