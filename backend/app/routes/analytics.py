"""Analytics API routes."""

from typing import Optional
from fastapi import APIRouter, Query
from app.services.analytics_service import AnalyticsService

router = APIRouter()
analytics_service = AnalyticsService()


@router.get("/analytics/summary")
async def get_analytics_summary(
    group_by: str = Query(..., description="Group by dimension: customer, workflow, task, model, provider"),
    from_date: Optional[str] = Query(None, alias="from", description="Start date (ISO format)"),
    to_date: Optional[str] = Query(None, alias="to", description="End date (ISO format)"),
):
    """
    Get aggregated cost analytics.

    Returns summary data grouped by the specified dimension.
    Includes metrics like total cost, average cost, call counts, error rates, etc.
    """
    if group_by not in ['customer', 'workflow', 'task', 'model', 'provider']:
        return {"error": "Invalid group_by parameter. Must be one of: customer, workflow, task, model, provider"}, 400

    summary = analytics_service.get_summary(
        group_by=group_by,
        from_date=from_date,
        to_date=to_date
    )

    return summary
