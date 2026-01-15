"""Analytics service for aggregating cost data."""

import json
from typing import List, Dict, Any, Optional
from collections import defaultdict
from app.storage import get_receipts, get_jobs, get_tasks


class AnalyticsService:
    """Service for aggregating and analyzing cost data."""

    @staticmethod
    def get_summary(
        group_by: str,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get aggregated cost summary.

        Args:
            group_by: Grouping dimension ('customer', 'workflow', 'task', 'model', 'provider')
            from_date: Start date filter (ISO format)
            to_date: End date filter (ISO format)

        Returns:
            Aggregated summary with rows of data
        """
        # Get all receipts with date filtering
        receipts = get_receipts(from_date=from_date, to_date=to_date)

        # Parse JSON fields
        for receipt in receipts:
            if isinstance(receipt.get('unit_price'), str):
                receipt['unit_price'] = json.loads(receipt['unit_price'])
            if isinstance(receipt.get('metadata'), str):
                receipt['metadata'] = json.loads(receipt['metadata'])

        # Aggregate by grouping dimension
        aggregated = defaultdict(lambda: {
            'calls': 0,
            'total_cost_usd': 0.0,
            'total_input_tokens': 0,
            'total_output_tokens': 0,
            'total_latency_ms': 0,
            'errors': 0
        })

        for receipt in receipts:
            # Determine grouping key
            if group_by == 'customer':
                key = receipt['customer_id']
            elif group_by == 'workflow':
                # Need to look up job to get workflow_name
                job_id = receipt['job_id']
                jobs = get_jobs()
                job = next((j for j in jobs if j['job_id'] == job_id), None)
                key = job['workflow_name'] if job else 'unknown'
            elif group_by == 'task':
                # Need to look up task to get task_name
                task_id = receipt['task_id']
                tasks = get_tasks()
                task = next((t for t in tasks if t['task_id'] == task_id), None)
                key = task['task_name'] if task else 'unknown'
            elif group_by == 'model':
                key = f"{receipt['provider']}:{receipt['model']}"
            elif group_by == 'provider':
                key = receipt['provider']
            else:
                key = 'unknown'

            # Aggregate metrics
            aggregated[key]['calls'] += 1
            aggregated[key]['total_cost_usd'] += receipt.get('cost_usd', 0.0)
            aggregated[key]['total_input_tokens'] += receipt.get('input_tokens', 0)
            aggregated[key]['total_output_tokens'] += receipt.get('output_tokens', 0)
            aggregated[key]['total_latency_ms'] += receipt.get('latency_ms', 0)
            if receipt.get('error'):
                aggregated[key]['errors'] += 1

        # Format results
        rows = []
        for key, metrics in aggregated.items():
            avg_cost = metrics['total_cost_usd'] / metrics['calls'] if metrics['calls'] > 0 else 0
            avg_latency = metrics['total_latency_ms'] / metrics['calls'] if metrics['calls'] > 0 else 0
            error_rate = metrics['errors'] / metrics['calls'] if metrics['calls'] > 0 else 0

            rows.append({
                'key': key,
                'calls': metrics['calls'],
                'total_cost_usd': round(metrics['total_cost_usd'], 6),
                'avg_cost_usd': round(avg_cost, 6),
                'total_tokens': metrics['total_input_tokens'] + metrics['total_output_tokens'],
                'avg_latency_ms': int(avg_latency),
                'error_rate': round(error_rate, 3),
                'errors': metrics['errors']
            })

        # Sort by total cost descending
        rows.sort(key=lambda x: x['total_cost_usd'], reverse=True)

        return {
            'group_by': group_by,
            'from_date': from_date,
            'to_date': to_date,
            'total_groups': len(rows),
            'rows': rows
        }
