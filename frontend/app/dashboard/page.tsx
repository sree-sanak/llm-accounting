'use client';

import { useState, useEffect } from 'react';
import { apiClient } from '@/lib/api-client';
import { AnalyticsSummary } from '@/lib/types';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { PROVIDER_COLORS } from '@/lib/constants';

export default function DashboardPage() {
  const [providerData, setProviderData] = useState<AnalyticsSummary | null>(null);
  const [workflowData, setWorkflowData] = useState<AnalyticsSummary | null>(null);
  const [customerData, setCustomerData] = useState<AnalyticsSummary | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAnalytics();
  }, []);

  const loadAnalytics = async () => {
    setLoading(true);
    try {
      const [providers, workflows, customers] = await Promise.all([
        apiClient.getAnalyticsSummary('provider'),
        apiClient.getAnalyticsSummary('workflow'),
        apiClient.getAnalyticsSummary('customer'),
      ]);
      setProviderData(providers);
      setWorkflowData(workflows);
      setCustomerData(customers);
    } catch (error) {
      console.error('Failed to load analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  // Calculate KPIs
  const totalSpend = providerData?.rows.reduce((sum, row) => sum + row.total_cost_usd, 0) || 0;
  const totalCalls = providerData?.rows.reduce((sum, row) => sum + row.calls, 0) || 0;
  const avgCostPerJob = totalCalls > 0 ? totalSpend / totalCalls : 0;
  const topWorkflow = workflowData?.rows[0];
  const topCustomer = customerData?.rows[0];

  // Prepare chart data
  const providerChartData = providerData?.rows.map(row => ({
    name: row.key,
    cost: row.total_cost_usd,
    calls: row.calls,
  })) || [];

  const workflowChartData = workflowData?.rows.map(row => ({
    name: row.key,
    cost: row.total_cost_usd,
    calls: row.calls,
  })) || [];

  const CHART_COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

  if (loading) {
    return (
      <div className="px-4 sm:px-0">
        <div className="flex items-center justify-center h-64">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900"></div>
          <p className="ml-3 text-sm text-gray-500">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="px-4 sm:px-0">
      <div className="mb-8">
        <h2 className="text-2xl font-bold text-gray-900">Cost Dashboard</h2>
        <p className="mt-1 text-sm text-gray-500">
          Analytics and insights across all AI usage
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-white shadow rounded-lg p-6">
          <div className="text-sm font-medium text-gray-500">Total Spend</div>
          <div className="mt-2 text-3xl font-bold text-gray-900">
            ${totalSpend.toFixed(4)}
          </div>
          <div className="mt-2 text-xs text-gray-500">
            {totalCalls} total calls
          </div>
        </div>

        <div className="bg-white shadow rounded-lg p-6">
          <div className="text-sm font-medium text-gray-500">Avg Cost per Call</div>
          <div className="mt-2 text-3xl font-bold text-gray-900">
            ${avgCostPerJob.toFixed(6)}
          </div>
          <div className="mt-2 text-xs text-gray-500">
            Across all workflows
          </div>
        </div>

        <div className="bg-white shadow rounded-lg p-6">
          <div className="text-sm font-medium text-gray-500">Top Workflow</div>
          <div className="mt-2 text-lg font-bold text-gray-900">
            {topWorkflow?.key || 'N/A'}
          </div>
          <div className="mt-2 text-xs text-gray-500">
            ${topWorkflow?.total_cost_usd.toFixed(6) || '0'} total
          </div>
        </div>

        <div className="bg-white shadow rounded-lg p-6">
          <div className="text-sm font-medium text-gray-500">Top Customer</div>
          <div className="mt-2 text-lg font-bold text-gray-900">
            {topCustomer?.key || 'N/A'}
          </div>
          <div className="mt-2 text-xs text-gray-500">
            ${topCustomer?.total_cost_usd.toFixed(6) || '0'} total
          </div>
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Provider Pie Chart */}
        <div className="bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Spend by Provider
          </h3>
          {providerChartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={providerChartData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="cost"
                >
                  {providerChartData.map((entry, index) => (
                    <Cell
                      key={`cell-${index}`}
                      fill={PROVIDER_COLORS[entry.name] || CHART_COLORS[index % CHART_COLORS.length]}
                    />
                  ))}
                </Pie>
                <Tooltip
                  formatter={(value: number) => `$${value.toFixed(6)}`}
                />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-64 flex items-center justify-center text-gray-500">
              No data available
            </div>
          )}
        </div>

        {/* Workflow Bar Chart */}
        <div className="bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Spend by Workflow
          </h3>
          {workflowChartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={workflowChartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis tickFormatter={(value) => `$${value.toFixed(6)}`} />
                <Tooltip formatter={(value: number) => `$${value.toFixed(6)}`} />
                <Legend />
                <Bar dataKey="cost" fill="#3b82f6" name="Cost (USD)" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-64 flex items-center justify-center text-gray-500">
              No data available
            </div>
          )}
        </div>
      </div>

      {/* Detailed Tables */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Provider Details */}
        <div className="bg-white shadow rounded-lg overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900">Provider Breakdown</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Provider
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Calls
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Total Cost
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Avg Cost
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {providerData?.rows.map((row) => (
                  <tr key={row.key}>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span
                        className="px-2 py-1 rounded text-xs font-medium"
                        style={{
                          backgroundColor: `${PROVIDER_COLORS[row.key]}20`,
                          color: PROVIDER_COLORS[row.key],
                        }}
                      >
                        {row.key}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {row.calls}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      ${row.total_cost_usd.toFixed(6)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      ${row.avg_cost_usd.toFixed(6)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Customer Details */}
        <div className="bg-white shadow rounded-lg overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900">Customer Breakdown</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Customer
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Calls
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Total Cost
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Avg Cost
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {customerData?.rows.map((row) => (
                  <tr key={row.key}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      {row.key}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {row.calls}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      ${row.total_cost_usd.toFixed(6)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      ${row.avg_cost_usd.toFixed(6)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Mock Budget Alerts */}
      <div className="mt-8">
        <div className="bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Budget Alerts (Demo)</h3>
          <div className="space-y-3">
            <div className="flex items-start p-3 bg-yellow-50 border border-yellow-200 rounded">
              <svg className="h-5 w-5 text-yellow-400 mr-3 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
              </svg>
              <div>
                <div className="text-sm font-medium text-yellow-800">
                  High Usage Alert
                </div>
                <div className="text-sm text-yellow-700 mt-1">
                  Customer Beta has exceeded their daily budget threshold
                </div>
              </div>
            </div>
            <div className="flex items-start p-3 bg-blue-50 border border-blue-200 rounded">
              <svg className="h-5 w-5 text-blue-400 mr-3 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
              </svg>
              <div>
                <div className="text-sm font-medium text-blue-800">
                  Cost Increase Detected
                </div>
                <div className="text-sm text-blue-700 mt-1">
                  Invoice extraction workflow costs increased by 40% due to fallback usage
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
