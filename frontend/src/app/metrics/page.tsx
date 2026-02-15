'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { apiCall } from '@/lib/apiClient';
import { MetricsChart } from '@/components/Charts';

export default function MetricsPage() {
  const router = useRouter();
  const [metricsData, setMetricsData] = useState<any[]>([]);
  const [metadata, setMetadata] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return;
    }

    fetchMetrics();
  }, [router]);

  const fetchMetrics = async () => {
    try {
      const [timeseries, overview] = await Promise.all([
        apiCall('/api/metrics/timeseries?metric_type=latency'),
        apiCall('/api/metrics/dashboard/overview'),
      ]);

      const chartData = timeseries.data.map((d: any) => ({
        name: new Date(d.timestamp).toLocaleTimeString(),
        value: d.value,
      }));

      setMetricsData(chartData);
      setMetadata(overview);
    } catch (error) {
      console.error('Failed to fetch metrics:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="p-8 text-center">Loading...</div>;

  return (
    <div className="max-w-7xl mx-auto p-8">
      <h1 className="text-3xl font-bold mb-6">Metrics</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        <div className="card">
          <div className="text-sm text-gray-600">Latency (avg)</div>
          <div className="text-3xl font-bold">{metadata?.latency_ms.toFixed(2)}ms</div>
        </div>
        <div className="card">
          <div className="text-sm text-gray-600">Throughput</div>
          <div className="text-3xl font-bold">{metadata?.throughput_rps.toFixed(2)} rps</div>
        </div>
        <div className="card">
          <div className="text-sm text-gray-600">Error Rate</div>
          <div className="text-3xl font-bold text-red-600">{metadata?.error_rate.toFixed(2)}%</div>
        </div>
      </div>

      <div className="card">
        <h2 className="text-2xl font-bold mb-4">Latency Over Time</h2>
        <MetricsChart data={metricsData} type="line" />
      </div>
    </div>
  );
}
