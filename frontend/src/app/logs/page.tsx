'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { apiCall } from '@/lib/apiClient';

export default function LogsPage() {
  const router = useRouter();
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState({ service: '', level: '' });

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return;
    }

    fetchLogs();
  }, [router, filter]);

  const fetchLogs = async () => {
    try {
      const params = new URLSearchParams();
      if (filter.service) params.append('service_name', filter.service);
      if (filter.level) params.append('level', filter.level);
      params.append('limit', '100');

      const data = await apiCall(`/api/logs/?${params}`);
      setLogs(data);
    } catch (error) {
      console.error('Failed to fetch logs:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleIngestSampleLog = async () => {
    try {
      await apiCall('/api/logs/ingest', {
        method: 'POST',
        body: JSON.stringify({
          service_name: 'api-service',
          level: 'ERROR',
          message: 'Connection timeout: Failed to connect to database after 30s',
          metadata: { connection: 'postgres', timeout: 30000 },
        }),
      });
      await fetchLogs();
    } catch (error) {
      console.error('Failed to ingest log:', error);
    }
  };

  if (loading) return <div className="p-8 text-center">Loading...</div>;

  return (
    <div className="max-w-7xl mx-auto p-8">
      <h1 className="text-3xl font-bold mb-6">Logs Explorer</h1>

      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="flex flex-col md:flex-row gap-4 mb-4">
          <input
            type="text"
            placeholder="Filter by service..."
            value={filter.service}
            onChange={(e) => setFilter({ ...filter, service: e.target.value })}
            className="flex-1 px-4 py-2 border rounded-lg"
          />
          <select
            value={filter.level}
            onChange={(e) => setFilter({ ...filter, level: e.target.value })}
            className="px-4 py-2 border rounded-lg"
          >
            <option value="">All Levels</option>
            <option value="ERROR">ERROR</option>
            <option value="WARN">WARN</option>
            <option value="INFO">INFO</option>
            <option value="DEBUG">DEBUG</option>
          </select>
          <button onClick={handleIngestSampleLog} className="btn-primary">
            + Sample Log
          </button>
        </div>
      </div>

      <div className="space-y-4">
        {logs.length === 0 ? (
          <div className="bg-white rounded-lg shadow-md p-6 text-center text-gray-500">
            No logs found
          </div>
        ) : (
          logs.map((log) => (
            <div key={log.id} className="bg-white rounded-lg shadow-md p-4">
              <div className="flex justify-between items-start mb-2">
                <div>
                  <span className="font-semibold">{log.service_name}</span>
                  <span
                    className={`ml-2 px-3 py-1 rounded-full text-white text-sm font-bold ${
                      log.level === 'ERROR'
                        ? 'bg-red-600'
                        : log.level === 'WARN'
                        ? 'bg-yellow-600'
                        : 'bg-gray-600'
                    }`}
                  >
                    {log.level}
                  </span>
                </div>
                <span className="text-xs text-gray-500">
                  {new Date(log.timestamp).toLocaleString()}
                </span>
              </div>
              <p className="text-gray-700 mb-2">{log.message}</p>
              <div className="flex gap-2">
                <button className="text-blue-600 hover:underline text-sm">View Analysis</button>
                <button className="text-blue-600 hover:underline text-sm">Ask AI</button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
