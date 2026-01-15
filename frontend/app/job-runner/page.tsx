'use client';

import { useState } from 'react';
import { apiClient } from '@/lib/api-client';
import { CUSTOMERS, WORKFLOWS, SAMPLE_INPUTS, PROVIDER_COLORS, STATUS_COLORS } from '@/lib/constants';
import { TaskExecution } from '@/lib/types';

export default function JobRunnerPage() {
  const [selectedCustomer, setSelectedCustomer] = useState('cust_alpha');
  const [selectedWorkflow, setSelectedWorkflow] = useState('support_ticket_autopilot');
  const [isRunning, setIsRunning] = useState(false);
  const [tasks, setTasks] = useState<TaskExecution[]>([]);
  const [jobId, setJobId] = useState<string | null>(null);
  const [totalCost, setTotalCost] = useState(0);

  const runJob = async () => {
    setIsRunning(true);
    setTasks([]);
    setTotalCost(0);

    const workflow = WORKFLOWS[selectedWorkflow as keyof typeof WORKFLOWS];
    const newJobId = `job_${Date.now()}`;
    setJobId(newJobId);

    // Get sample input based on workflow
    const input = selectedWorkflow === 'support_ticket_autopilot'
      ? SAMPLE_INPUTS.support_ticket
      : SAMPLE_INPUTS.invoice;

    let accumulatedCost = 0;

    // Execute tasks sequentially
    for (let i = 0; i < workflow.tasks.length; i++) {
      const task = workflow.tasks[i];

      // Skip mock tasks
      if (task.provider === 'mock') {
        const mockTask: TaskExecution = {
          request_id: `req_mock_${Date.now()}`,
          provider: 'mock',
          model: task.model,
          output: 'Mock tool call executed',
          usage: { input_tokens: 0, output_tokens: 0 },
          receipt_id: `rcpt_mock_${Date.now()}`,
          cost_estimate_usd: 0,
          latency_ms: 50,
          status: 'success',
          task_name: task.task_name,
        };
        setTasks(prev => [...prev, mockTask]);
        continue;
      }

      try {
        const result = await apiClient.executeAICall({
          customer_id: selectedCustomer,
          job_id: newJobId,
          workflow_name: selectedWorkflow,
          task_name: task.task_name,
          provider: task.provider,
          model: task.model,
          messages: [{ role: 'user', content: input }],
          metadata: {
            feature: 'demo',
            environment: 'demo',
          },
          simulate_failure: task.simulate_failure || false,
        });

        const taskExecution: TaskExecution = {
          ...result,
          task_name: task.task_name,
        };

        setTasks(prev => [...prev, taskExecution]);
        accumulatedCost += result.cost_estimate_usd;
        setTotalCost(accumulatedCost);

        // If task failed and has fallback, run fallback
        if (result.status === 'failed' && task.simulate_failure && workflow.tasks[i + 1]) {
          // The next task is the fallback
          continue;
        }
      } catch (error) {
        console.error('Task failed:', error);
      }
    }

    setIsRunning(false);
  };

  return (
    <div className="px-4 sm:px-0">
      <div className="mb-8">
        <h2 className="text-2xl font-bold text-gray-900">Job Runner</h2>
        <p className="mt-1 text-sm text-gray-500">
          Execute AI workflows and see real-time cost attribution
        </p>
      </div>

      {/* Controls */}
      <div className="bg-white shadow rounded-lg p-6 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {/* Customer Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Customer
            </label>
            <select
              value={selectedCustomer}
              onChange={(e) => setSelectedCustomer(e.target.value)}
              disabled={isRunning}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500"
            >
              {CUSTOMERS.map(customer => (
                <option key={customer.id} value={customer.id}>
                  {customer.name}
                </option>
              ))}
            </select>
          </div>

          {/* Workflow Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Workflow
            </label>
            <select
              value={selectedWorkflow}
              onChange={(e) => setSelectedWorkflow(e.target.value)}
              disabled={isRunning}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500"
            >
              {Object.entries(WORKFLOWS).map(([key, workflow]) => (
                <option key={key} value={key}>
                  {workflow.name}
                </option>
              ))}
            </select>
          </div>

          {/* Run Button */}
          <div className="flex items-end">
            <button
              onClick={runJob}
              disabled={isRunning}
              className="w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed font-medium"
            >
              {isRunning ? 'Running...' : 'Run Job'}
            </button>
          </div>
        </div>
      </div>

      {/* Job Info */}
      {jobId && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
          <div className="flex justify-between items-center">
            <div>
              <span className="text-sm font-medium text-blue-900">Job ID:</span>{' '}
              <span className="text-sm text-blue-700 font-mono">{jobId}</span>
            </div>
            <div>
              <span className="text-sm font-medium text-blue-900">Total Cost:</span>{' '}
              <span className="text-lg font-bold text-blue-700">
                ${totalCost.toFixed(6)}
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Timeline */}
      {tasks.length > 0 && (
        <div className="bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Task Timeline</h3>
          <div className="space-y-4">
            {tasks.map((task, index) => (
              <div
                key={task.receipt_id}
                className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <span className="text-lg font-semibold text-gray-900">
                        {index + 1}. {task.task_name}
                      </span>
                      <span
                        className="px-2 py-1 rounded text-xs font-medium text-white"
                        style={{
                          backgroundColor: STATUS_COLORS[task.status] || STATUS_COLORS.pending
                        }}
                      >
                        {task.status}
                      </span>
                    </div>
                    <div className="flex items-center gap-4 text-sm text-gray-600 mb-2">
                      <span
                        className="px-2 py-1 rounded font-medium"
                        style={{
                          backgroundColor: `${PROVIDER_COLORS[task.provider]}20`,
                          color: PROVIDER_COLORS[task.provider]
                        }}
                      >
                        {task.provider}:{task.model}
                      </span>
                      <span>{task.latency_ms}ms</span>
                      <span>{task.usage.input_tokens + task.usage.output_tokens} tokens</span>
                    </div>
                    {task.output && (
                      <div className="mt-2 p-3 bg-gray-50 rounded text-sm text-gray-700 font-mono">
                        {task.output.substring(0, 200)}
                        {task.output.length > 200 && '...'}
                      </div>
                    )}
                    {task.error && (
                      <div className="mt-2 p-3 bg-red-50 rounded text-sm text-red-700">
                        Error: {task.error}
                      </div>
                    )}
                  </div>
                  <div className="ml-4 text-right">
                    <div className="text-2xl font-bold text-gray-900">
                      ${task.cost_estimate_usd.toFixed(6)}
                    </div>
                    <div className="text-xs text-gray-500">cost</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Empty State */}
      {tasks.length === 0 && !isRunning && (
        <div className="bg-white shadow rounded-lg p-12 text-center">
          <svg
            className="mx-auto h-12 w-12 text-gray-400"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M13 10V3L4 14h7v7l9-11h-7z"
            />
          </svg>
          <h3 className="mt-2 text-sm font-medium text-gray-900">No jobs run yet</h3>
          <p className="mt-1 text-sm text-gray-500">
            Select a customer and workflow, then click Run Job to get started.
          </p>
        </div>
      )}
    </div>
  );
}
