"""JSON file-based storage for demo purposes."""

import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from threading import Lock

# File paths
DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
CUSTOMERS_FILE = os.path.join(DATA_DIR, 'customers.json')
JOBS_FILE = os.path.join(DATA_DIR, 'jobs.json')
TASKS_FILE = os.path.join(DATA_DIR, 'tasks.json')
RECEIPTS_FILE = os.path.join(DATA_DIR, 'receipts.json')

# Thread locks for file operations
_locks = {
    'customers': Lock(),
    'jobs': Lock(),
    'tasks': Lock(),
    'receipts': Lock(),
}


def _ensure_data_dir():
    """Ensure data directory exists."""
    os.makedirs(DATA_DIR, exist_ok=True)


def _read_json_file(filepath: str) -> List[Dict[str, Any]]:
    """Read JSON file, return empty list if doesn't exist."""
    if not os.path.exists(filepath):
        return []
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def _write_json_file(filepath: str, data: List[Dict[str, Any]]):
    """Write data to JSON file."""
    _ensure_data_dir()
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)


# Customer operations
def get_customers() -> List[Dict[str, Any]]:
    """Get all customers."""
    with _locks['customers']:
        return _read_json_file(CUSTOMERS_FILE)


def get_customer(customer_id: str) -> Optional[Dict[str, Any]]:
    """Get customer by ID."""
    customers = get_customers()
    return next((c for c in customers if c['customer_id'] == customer_id), None)


def create_customer(customer: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new customer."""
    with _locks['customers']:
        customers = _read_json_file(CUSTOMERS_FILE)
        customer['created_at'] = datetime.utcnow().isoformat()
        customers.append(customer)
        _write_json_file(CUSTOMERS_FILE, customers)
    return customer


# Job operations
def get_jobs(customer_id: Optional[str] = None, workflow_name: Optional[str] = None) -> List[Dict[str, Any]]:
    """Get jobs with optional filtering."""
    with _locks['jobs']:
        jobs = _read_json_file(JOBS_FILE)
        if customer_id:
            jobs = [j for j in jobs if j.get('customer_id') == customer_id]
        if workflow_name:
            jobs = [j for j in jobs if j.get('workflow_name') == workflow_name]
        return jobs


def get_job(job_id: str) -> Optional[Dict[str, Any]]:
    """Get job by ID."""
    jobs = get_jobs()
    return next((j for j in jobs if j['job_id'] == job_id), None)


def create_job(job: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new job."""
    with _locks['jobs']:
        jobs = _read_json_file(JOBS_FILE)
        job['started_at'] = job.get('started_at', datetime.utcnow().isoformat())
        job['status'] = job.get('status', 'running')
        job['total_cost_usd'] = job.get('total_cost_usd', 0.0)
        jobs.append(job)
        _write_json_file(JOBS_FILE, jobs)
    return job


def update_job(job_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Update a job."""
    with _locks['jobs']:
        jobs = _read_json_file(JOBS_FILE)
        for i, job in enumerate(jobs):
            if job['job_id'] == job_id:
                jobs[i].update(updates)
                _write_json_file(JOBS_FILE, jobs)
                return jobs[i]
    return None


# Task operations
def get_tasks(job_id: Optional[str] = None) -> List[Dict[str, Any]]:
    """Get tasks with optional job filtering."""
    with _locks['tasks']:
        tasks = _read_json_file(TASKS_FILE)
        if job_id:
            tasks = [t for t in tasks if t.get('job_id') == job_id]
        return tasks


def get_task(task_id: str) -> Optional[Dict[str, Any]]:
    """Get task by ID."""
    tasks = get_tasks()
    return next((t for t in tasks if t['task_id'] == task_id), None)


def create_task(task: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new task."""
    with _locks['tasks']:
        tasks = _read_json_file(TASKS_FILE)
        task['started_at'] = task.get('started_at', datetime.utcnow().isoformat())
        task['status'] = task.get('status', 'pending')
        task['attempt'] = task.get('attempt', 1)
        task['cost_usd'] = task.get('cost_usd', 0.0)
        tasks.append(task)
        _write_json_file(TASKS_FILE, tasks)
    return task


def update_task(task_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Update a task."""
    with _locks['tasks']:
        tasks = _read_json_file(TASKS_FILE)
        for i, task in enumerate(tasks):
            if task['task_id'] == task_id:
                tasks[i].update(updates)
                _write_json_file(TASKS_FILE, tasks)
                return tasks[i]
    return None


# Receipt operations
def get_receipts(
    customer_id: Optional[str] = None,
    job_id: Optional[str] = None,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Get receipts with optional filtering."""
    with _locks['receipts']:
        receipts = _read_json_file(RECEIPTS_FILE)

        if customer_id:
            receipts = [r for r in receipts if r.get('customer_id') == customer_id]
        if job_id:
            receipts = [r for r in receipts if r.get('job_id') == job_id]
        if provider:
            receipts = [r for r in receipts if r.get('provider') == provider]
        if model:
            receipts = [r for r in receipts if r.get('model') == model]
        if from_date:
            receipts = [r for r in receipts if r.get('timestamp', '') >= from_date]
        if to_date:
            receipts = [r for r in receipts if r.get('timestamp', '') <= to_date]

        # Sort by timestamp descending (most recent first)
        receipts.sort(key=lambda r: r.get('timestamp', ''), reverse=True)

        return receipts


def get_receipt(receipt_id: str) -> Optional[Dict[str, Any]]:
    """Get receipt by ID."""
    receipts = get_receipts()
    return next((r for r in receipts if r['receipt_id'] == receipt_id), None)


def create_receipt(receipt: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new receipt."""
    with _locks['receipts']:
        receipts = _read_json_file(RECEIPTS_FILE)
        receipt['timestamp'] = receipt.get('timestamp', datetime.utcnow().isoformat())
        receipts.append(receipt)
        _write_json_file(RECEIPTS_FILE, receipts)
    return receipt


def init_storage():
    """Initialize storage with seed data if files don't exist."""
    _ensure_data_dir()

    # Initialize customers if file doesn't exist
    if not os.path.exists(CUSTOMERS_FILE):
        seed_data_path = os.path.join(DATA_DIR, 'seed_data.json')
        if os.path.exists(seed_data_path):
            with open(seed_data_path, 'r') as f:
                seed_data = json.load(f)
            _write_json_file(CUSTOMERS_FILE, seed_data.get('customers', []))

    # Initialize empty files for jobs, tasks, receipts if they don't exist
    if not os.path.exists(JOBS_FILE):
        _write_json_file(JOBS_FILE, [])
    if not os.path.exists(TASKS_FILE):
        _write_json_file(TASKS_FILE, [])
    if not os.path.exists(RECEIPTS_FILE):
        _write_json_file(RECEIPTS_FILE, [])
