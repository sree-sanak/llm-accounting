"""AI Gateway API routes."""

from fastapi import APIRouter, HTTPException
from app.schemas.ai_gateway import AIGatewayRequest, AIGatewayResponse
from app.services.gateway_service import GatewayService

router = APIRouter()
gateway_service = GatewayService()


@router.post("/ai", response_model=AIGatewayResponse)
async def execute_ai_call(request: AIGatewayRequest):
    """
    Execute an AI call through the gateway.

    This endpoint:
    1. Routes the request to the appropriate vendor
    2. Tracks usage and calculates cost
    3. Generates a verifiable receipt
    4. Returns the response with cost attribution
    """
    try:
        # Convert Pydantic models to dicts for service layer
        messages = [msg.dict() for msg in request.messages]

        result = await gateway_service.execute_ai_call(
            customer_id=request.customer_id,
            job_id=request.job_id,
            workflow_name=request.workflow_name,
            task_id=request.task_id,
            task_name=request.task_name,
            provider=request.provider,
            model=request.model,
            messages=messages,
            metadata=request.metadata,
            simulate_failure=request.simulate_failure or False
        )

        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
