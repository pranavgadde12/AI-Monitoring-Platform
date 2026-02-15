'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { apiCall } from '@/lib/apiClient';
import { MetricsChart } from '@/components/Charts';

export default function Dashboard() {
  const router = useRouter();
  const [stats, setStats] = useState<any>(null);
  const [incidents, setIncidents] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return;
    }

    fetchData();
  }, [router]);

  const fetchData = async () => {
    try {
      const [statsData, incidentsData] = await Promise.all([
        apiCall('/api/metrics/dashboard/overview'),
        apiCall('/api/incidents/stats/count'),
      ]);

      setStats(statsData);
      setIncidents(incidentsData);
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="p-8 text-center">Loading...</div>;

  return (
    <div className="max-w-7xl mx-auto p-8">
      <h1 className="text-4xl font-bold mb-8">Dashboard</h1>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="card">
          <div className="text-sm text-gray-600">Error Rate</div>
          <div className="text-3xl font-bold text-red-600">
            {stats?.error_rate.toFixed(2)}%
          </div>
          <div className="text-xs text-gray-500">{stats?.error_count} errors in 24h</div>
        </div>

        <div className="card">
          <div className="text-sm text-gray-600">Latency (avg)</div>
          <div className="text-3xl font-bold text-blue-600">
            {stats?.latency_ms.toFixed(2)}ms
          </div>
        </div>

        <div className="card">
          <div className="text-sm text-gray-600">Throughput</div>
          <div className="text-3xl font-bold text-green-600">
            {stats?.throughput_rps.toFixed(2)} rps
          </div>
        </div>

        <div className="card">
          <div className="text-sm text-gray-600">Active Services</div>
          <div className="text-3xl font-bold text-purple-600">
            {stats?.active_services}
          </div>
        </div>
      </div>

      {/* Incidents */}
      <div className="card mb-8">
        <h2 className="text-2xl font-bold mb-4">Incidents Summary</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <div className="text-2xl font-bold">{incidents?.total_incidents}</div>
            <div className="text-sm text-gray-600">Total Incidents</div>
          </div>
          <div>
            <div className="text-2xl font-bold text-red-600">{incidents?.unresolved}</div>
            <div className="text-sm text-gray-600">Unresolved</div>
          </div>
          <div>
            <div className="text-2xl font-bold text-orange-600">{incidents?.critical}</div>
            <div className="text-sm text-gray-600">Critical</div>
          </div>
          <div>
            <div className="text-2xl font-bold text-green-600">
              {(incidents?.resolved_rate * 100).toFixed(0)}%
            </div>
            <div className="text-sm text-gray-600">Resolution Rate</div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="card">
          <h2 className="text-xl font-bold mb-4">Quick Actions</h2>
          <div className="space-y-3">
            <a href="/logs" className="btn-primary inline-block w-full text-center">
              View Logs
            </a>
            <a href="/chat" className="btn-primary inline-block w-full text-center">
              Chat with AI
            </a>
            <a href="/metrics" className="btn-primary inline-block w-full text-center">
              View Metrics
            </a>
          </div>
        </div>

        <div className="card">
          <h2 className="text-xl font-bold mb-4">System Health</h2>
          <p className="text-sm text-gray-600 mb-2">Overall Status: Operational</p>
          <div className="bg-green-100 rounded-full h-2 mb-4" style={{ width: '95%' }}></div>
          <p className="text-xs text-gray-500">Uptime: 99.9%</p>
        </div>
      </div>
    </div>
  );
}
