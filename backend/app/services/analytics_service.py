"""Analytics service — spending summaries and trend calculations."""
import logging
from datetime import date, timedelta
from typing import Dict, Any, Optional

from app.repositories.expense_repo import ExpenseRepository
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Computes spending summaries, trends, and AI-generated insights."""

    @staticmethod
    def get_summary(
        user_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> Dict[str, Any]:
        """Build a spending summary for the given date range.

        Defaults to the last 30 days if no dates are supplied.
        """
        if start_date is None:
            start_date = date.today() - timedelta(days=30)
        if end_date is None:
            end_date = date.today()

        total = ExpenseRepository.total_spending(user_id, start_date, end_date)
        by_category = ExpenseRepository.spending_by_category(user_id, start_date, end_date)
        by_date = ExpenseRepository.spending_by_date(user_id, start_date, end_date)

        days_in_range = max((end_date - start_date).days, 1)
        avg_per_day = total / days_in_range

        top_category = max(by_category, key=lambda c: c["total"]) if by_category else None

        logger.info("Analytics summary generated for user_id=%d (%.2f total)", user_id, total)
        return {
            "total_spent": total,
            "average_per_day": round(avg_per_day, 2),
            "top_category": top_category["category_name"] if top_category else None,
            "by_category": by_category,
            "by_date": by_date,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
        }

    @staticmethod
    def get_insights(user_id: int) -> Dict[str, str]:
        """Generate AI-powered spending insights based on the last 30 days."""
        start_date = date.today() - timedelta(days=30)
        end_date = date.today()
        spending_data = ExpenseRepository.spending_by_category(user_id, start_date, end_date)
        insights = AIService.generate_insights(user_id, spending_data)
        return {"insights": insights, "period": f"{start_date.isoformat()} to {end_date.isoformat()}"}
