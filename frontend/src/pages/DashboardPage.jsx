import { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { analyticsAPI } from '../api/client';

const CHART_COLORS = ['#6366f1', '#a855f7', '#ec4899', '#f59e0b', '#22c55e', '#06b6d4', '#f97316', '#ef4444'];

export default function DashboardPage() {
  const [summary, setSummary] = useState(null);
  const [insights, setInsights] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [summaryRes, insightsRes] = await Promise.all([
        analyticsAPI.summary(),
        analyticsAPI.insights(),
      ]);
      setSummary(summaryRes.data);
      setInsights(insightsRes.data);
    } catch (err) {
      console.error('Failed to load dashboard data:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loading-spinner">
        <div className="spinner" />
      </div>
    );
  }

  const hasData = summary && summary.total_spent > 0;

  return (
    <div>
      <div className="page-header">
        <h1>Dashboard</h1>
      </div>

      {/* Stat Cards */}
      <div className="stats-grid">
        <div className="card stat-card">
          <span className="stat-label">Total Spent</span>
          <span className="stat-value">${(summary?.total_spent || 0).toFixed(2)}</span>
          <span className="stat-sub">{summary?.start_date} — {summary?.end_date}</span>
        </div>
        <div className="card stat-card">
          <span className="stat-label">Daily Average</span>
          <span className="stat-value">${(summary?.average_per_day || 0).toFixed(2)}</span>
          <span className="stat-sub">per day</span>
        </div>
        <div className="card stat-card">
          <span className="stat-label">Top Category</span>
          <span className="stat-value" style={{ fontSize: '1.25rem' }}>{summary?.top_category || '—'}</span>
          <span className="stat-sub">highest spending</span>
        </div>
      </div>

      {hasData ? (
        <>
          {/* Charts */}
          <div className="charts-grid">
            {/* Pie Chart — By Category */}
            <div className="card chart-card">
              <h3>Spending by Category</h3>
              <ResponsiveContainer width="100%" height={280}>
                <PieChart>
                  <Pie
                    data={summary.by_category}
                    dataKey="total"
                    nameKey="category_name"
                    cx="50%"
                    cy="50%"
                    outerRadius={100}
                    label={({ category_name, total }) => `${category_name}: $${total.toFixed(0)}`}
                  >
                    {summary.by_category.map((entry, i) => (
                      <Cell key={entry.category_id} fill={entry.color || CHART_COLORS[i % CHART_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(v) => `$${Number(v).toFixed(2)}`} contentStyle={{ background: '#1a1a2e', border: '1px solid #2a2a40', borderRadius: 8, color: '#f0f0f5' }} />
                </PieChart>
              </ResponsiveContainer>
            </div>

            {/* Bar Chart — By Date */}
            <div className="card chart-card">
              <h3>Daily Spending (Last 30 Days)</h3>
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={summary.by_date}>
                  <XAxis dataKey="date" tick={{ fill: '#9898b0', fontSize: 11 }} tickFormatter={(d) => d.slice(5)} />
                  <YAxis tick={{ fill: '#9898b0', fontSize: 11 }} tickFormatter={(v) => `$${v}`} />
                  <Tooltip formatter={(v) => `$${Number(v).toFixed(2)}`} contentStyle={{ background: '#1a1a2e', border: '1px solid #2a2a40', borderRadius: 8, color: '#f0f0f5' }} />
                  <Bar dataKey="total" fill="#6366f1" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* AI Insights */}
          <div className="card insights-card">
            <h3>✨ AI Insights</h3>
            <div className="insights-content">{insights?.insights || 'No insights available.'}</div>
          </div>
        </>
      ) : (
        <div className="card empty-state">
          <div className="empty-icon">📊</div>
          <h3>No data yet</h3>
          <p>Add some expenses to see your spending dashboard come alive!</p>
        </div>
      )}
    </div>
  );
}
