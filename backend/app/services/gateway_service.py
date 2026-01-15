"""Gateway service for orchestrating AI calls across vendors."""

from typing import List, Dict, Any, Optional
from datetime import datetime
from app.adapters.openai_adapter import OpenAIAdapter
from app.adapters.anthropic_adapter import AnthropicAdapter
from app.adapters.google_adapter import GoogleAdapter
from app.adapters.openrouter_adapter import OpenRouterAdapter
from app.services.pricing_service import PricingService
from app.services.receipt_service import ReceiptService
from app.utils.id_generator import generate_request_id, generate_job_id, generate_task_id
from app.storage import create_job, update_job, create_task, update_task, get_job


class GatewayService:
    """Service for orchestrating AI calls and generating receipts."""

    def __init__(self):
        self.adapters = {
            'openai': OpenAIAdapter(),
            'anthropic': AnthropicAdapter(),
            'google': GoogleAdapter(),
            'openrouter': OpenRouterAdapter(),
        }
        self.pricing_service = PricingService()
        self.receipt_service = ReceiptService()

    async def execute_ai_call(
        self,
        customer_id: str,
        job_id: Optional[str],
        workflow_name: str,
        task_id: Optional[str],
        task_name: str,
        provider: str,
        model: str,
        messages: List[Dict[str, str]],
        metadata: Optional[Dict[str, Any]] = None,
        simulate_failure: bool = False
    ) -> Dict[str, Any]:
        """
        Execute an AI call through the appropriate vendor adapter.

        Args:
            customer_id: Customer identifier
            job_id: Job identifier (auto-generated if not provided)
            workflow_name: Workflow name
            task_id: Task identifier (auto-generated if not provided)
            task_name: Task name
            provider: Provider name ('openai', 'anthropic', 'google')
            model: Model name
            messages: Chat messages
            metadata: Additional metadata
            simulate_failure: Whether to simulate a failure (for demo)

        Returns:
            Response dict with output, usage, receipt_id, etc.
        """
        # Generate IDs if not provided
        if not job_id:
            job_id = generate_job_id()
        if not task_id:
            task_id = generate_task_id()
        request_id = generate_request_id()

        # Create or update job record
        existing_job = get_job(job_id)
        if not existing_job:
            create_job({
                'job_id': job_id,
                'customer_id': customer_id,
                'workflow_name': workflow_name,
                'started_at': datetime.utcnow().isoformat(),
                'status': 'running',
                'total_cost_usd': 0.0,
                'tags': metadata.get('tags', {}) if metadata else {}
            })

        # Create task record
        create_task({
            'task_id': task_id,
            'job_id': job_id,
            'task_name': task_name,
            'provider': provider,
            'model': model,
            'started_at': datetime.utcnow().isoformat(),
            'status': 'running',
            'attempt': 1,
            'cost_usd': 0.0
        })

        error_message = None
        output = None
        input_tokens = 0
        output_tokens = 0
        latency_ms = 0

        try:
            # Get appropriate adapter
            adapter = self.adapters.get(provider.lower())
            if not adapter:
                raise ValueError(f"Unknown provider: {provider}")

            # Make vendor call
            response = await adapter.call(
                messages=messages,
                model=model,
                task_name=task_name,
                simulate_failure=simulate_failure
            )

            output = response.output
            input_tokens = response.input_tokens
            output_tokens = response.output_tokens
            latency_ms = response.latency_ms

            # Calculate cost
            cost_data = self.pricing_service.calculate_cost(
                provider=provider,
                model=model,
                input_tokens=input_tokens,
                output_tokens=output_tokens
            )

            # Update task as successful
            update_task(task_id, {
                'ended_at': datetime.utcnow().isoformat(),
                'status': 'success',
                'cost_usd': cost_data['cost_usd']
            })

            # Generate receipt
            receipt = self.receipt_service.generate_receipt(
                customer_id=customer_id,
                job_id=job_id,
                task_id=task_id,
                request_id=request_id,
                provider=provider,
                model=model,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost_usd=cost_data['cost_usd'],
                unit_price=cost_data['unit_price'],
                latency_ms=latency_ms,
                error=None,
                metadata=metadata or {}
            )

            # Update job's total cost
            job = get_job(job_id)
            new_total = job.get('total_cost_usd', 0.0) + cost_data['cost_usd']
            update_job(job_id, {'total_cost_usd': new_total})

            return {
                'request_id': request_id,
                'provider': provider,
                'model': model,
                'output': output,
                'usage': {
                    'input_tokens': input_tokens,
                    'output_tokens': output_tokens
                },
                'receipt_id': receipt['receipt_id'],
                'cost_estimate_usd': cost_data['cost_usd'],
                'latency_ms': latency_ms,
                'status': 'success'
            }

        except Exception as e:
            error_message = str(e)

            # Update task as failed
            update_task(task_id, {
                'ended_at': datetime.utcnow().isoformat(),
                'status': 'failed'
            })

            # Generate receipt with error
            receipt = self.receipt_service.generate_receipt(
                customer_id=customer_id,
                job_id=job_id,
                task_id=task_id,
                request_id=request_id,
                provider=provider,
                model=model,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost_usd=0.0,
                unit_price={'input_per_1k': 0, 'output_per_1k': 0, 'currency': 'USD'},
                latency_ms=latency_ms,
                error=error_message,
                metadata=metadata or {}
            )

            return {
                'request_id': request_id,
                'provider': provider,
                'model': model,
                'output': None,
                'usage': {
                    'input_tokens': input_tokens,
                    'output_tokens': output_tokens
                },
                'receipt_id': receipt['receipt_id'],
                'cost_estimate_usd': 0.0,
                'latency_ms': latency_ms,
                'status': 'failed',
                'error': error_message
            }
