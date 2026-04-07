'use client';

import { useEffect, useState } from 'react';
import { Bell, Plus, Trash2, Mail, Webhook } from 'lucide-react';

interface Alert {
  id: string;
  email: string | null;
  webhook_url: string | null;
  company_id: string | null;
  document_id: string | null;
  min_significance: number;
  is_active: boolean;
}

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    email: '',
    webhook_url: '',
    company_slug: '',
    min_significance: 0,
  });

  const fetchAlerts = () => {
    fetch('/api/v1/alerts')
      .then((res) => res.json())
      .then((data) => {
        setAlerts(data.alerts || []);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  };

  useEffect(() => {
    fetchAlerts();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    const payload: any = {
      min_significance: formData.min_significance,
    };
    if (formData.email) payload.email = formData.email;
    if (formData.webhook_url) payload.webhook_url = formData.webhook_url;
    if (formData.company_slug) payload.company_slug = formData.company_slug;

    try {
      const res = await fetch('/api/v1/alerts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      if (res.ok) {
        setShowForm(false);
        setFormData({ email: '', webhook_url: '', company_slug: '', min_significance: 0 });
        fetchAlerts();
      }
    } catch (err) {
      console.error(err);
    }
  };

  const deleteAlert = async (id: string) => {
    try {
      await fetch(`/api/v1/alerts/${id}`, { method: 'DELETE' });
      fetchAlerts();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-3xl font-bold">Alert Subscriptions</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="bg-brand-600 text-white px-4 py-2 rounded-lg hover:bg-brand-700 flex items-center"
        >
          <Plus className="h-4 w-4 mr-2" />
          New Alert
        </button>
      </div>

      {showForm && (
        <div className="bg-white rounded-lg border border-gray-200 p-6 mb-8">
          <h2 className="text-lg font-semibold mb-4">Create Alert</h2>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Email
                </label>
                <input
                  type="email"
                  value={formData.email}
                  onChange={(e) =>
                    setFormData({ ...formData, email: e.target.value })
                  }
                  className="w-full border border-gray-200 rounded-lg px-3 py-2"
                  placeholder="your@email.com"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Webhook URL
                </label>
                <input
                  type="url"
                  value={formData.webhook_url}
                  onChange={(e) =>
                    setFormData({ ...formData, webhook_url: e.target.value })
                  }
                  className="w-full border border-gray-200 rounded-lg px-3 py-2"
                  placeholder="https://..."
                />
              </div>
            </div>
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Company (optional)
                </label>
                <input
                  type="text"
                  value={formData.company_slug}
                  onChange={(e) =>
                    setFormData({ ...formData, company_slug: e.target.value })
                  }
                  className="w-full border border-gray-200 rounded-lg px-3 py-2"
                  placeholder="openai, anthropic, etc."
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Minimum Significance
                </label>
                <select
                  value={formData.min_significance}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      min_significance: parseFloat(e.target.value),
                    })
                  }
                  className="w-full border border-gray-200 rounded-lg px-3 py-2"
                >
                  <option value={0}>All changes</option>
                  <option value={0.4}>Medium & High only</option>
                  <option value={0.7}>High only</option>
                </select>
              </div>
            </div>
            <div className="flex space-x-2">
              <button
                type="submit"
                className="bg-brand-600 text-white px-4 py-2 rounded-lg hover:bg-brand-700"
              >
                Create Alert
              </button>
              <button
                type="button"
                onClick={() => setShowForm(false)}
                className="bg-gray-100 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-200"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {loading ? (
        <div className="space-y-4">
          {Array.from({ length: 3 }).map((_, i) => (
            <div key={i} className="bg-gray-100 animate-pulse rounded-lg h-20" />
          ))}
        </div>
      ) : alerts.length === 0 ? (
        <div className="text-center py-12 text-gray-500 bg-white rounded-lg border border-gray-200">
          <Bell className="h-12 w-12 mx-auto mb-4 opacity-50" />
          <p>No alerts configured.</p>
          <p className="text-sm mt-2">
            Create an alert to get notified when documents change.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {alerts.map((alert) => (
            <div
              key={alert.id}
              className="bg-white rounded-lg border border-gray-200 p-4 flex items-center justify-between"
            >
              <div className="flex items-center space-x-4">
                {alert.email ? (
                  <div className="flex items-center text-gray-600">
                    <Mail className="h-5 w-5 mr-2" />
                    {alert.email}
                  </div>
                ) : (
                  <div className="flex items-center text-gray-600">
                    <Webhook className="h-5 w-5 mr-2" />
                    {alert.webhook_url?.substring(0, 40)}...
                  </div>
                )}
                <span className="text-gray-300">•</span>
                <span className="text-sm text-gray-500">
                  Min significance: {alert.min_significance}
                </span>
              </div>
              <button
                onClick={() => deleteAlert(alert.id)}
                className="text-red-600 hover:text-red-700 p-2"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
