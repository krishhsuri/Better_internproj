"""AI service — Groq API integration for categorization and insights."""
import json
import logging
from typing import Optional, List, Dict, Any

from flask import current_app

from app.repositories.category_repo import CategoryRepository

logger = logging.getLogger(__name__)


class AIService:
    """Handles all interactions with the Groq API.

    Design principles:
    - Every method has a safe fallback if the API is unreachable or the key is missing.
    - All API calls and responses are logged for observability.
    - AI suggestions are advisory — never authoritative.
    """

    @staticmethod
    def _get_client():
        """Lazily create a Groq client.

        Returns None if the API key is not configured.
        """
        api_key = current_app.config.get("GROQ_API_KEY", "")
        if not api_key:
            logger.warning("GROQ_API_KEY not set — AI features disabled")
            return None

        try:
            from groq import Groq
            return Groq(api_key=api_key)
        except ImportError:
            logger.warning("groq package not installed — AI features disabled")
            return None

    @staticmethod
    def suggest_category(user_id: int, description: str) -> Optional[int]:
        """Ask LLM to suggest a category for an expense description.

        Returns:
            The category_id of the best match, or None on any failure.
        """
        client = AIService._get_client()
        if client is None:
            return None

        categories = CategoryRepository.find_by_user(user_id)
        if not categories:
            return None

        category_list = ", ".join(f'"{c.name}" (id={c.id})' for c in categories)
        prompt = (
            f"Given these expense categories: [{category_list}], "
            f"which category best fits this expense description: \"{description}\"?\n"
            "Respond with ONLY a JSON object: {\"category_id\": <id>}. "
            "If none fit well, respond with {\"category_id\": null}."
        )

        try:
            model = current_app.config.get("GROQ_MODEL", "llama-3.3-70b-versatile")
            logger.info("AI categorization request: description='%s'", description)
            response = client.chat.completions.create(
                model=model,
                max_tokens=100,
                messages=[{"role": "user", "content": prompt}],
            )
            text = response.choices[0].message.content.strip()
            logger.info("AI categorization response: %s", text)
            data = json.loads(text)
            return data.get("category_id")
        except Exception as exc:
            logger.error("AI categorization error: %s", exc)
            return None

    @staticmethod
    def generate_insights(user_id: int, spending_data: List[Dict[str, Any]]) -> str:
        """Ask LLM to generate natural-language spending insights.

        Returns:
            A human-readable insights string, or a default message on failure.
        """
        client = AIService._get_client()
        if client is None:
            return "AI insights are unavailable. Configure your API key to enable this feature."

        if not spending_data:
            return "No spending data available for analysis."

        data_summary = json.dumps(spending_data, indent=2)
        prompt = (
            "Analyze the following spending data and provide 3-5 concise, actionable insights. "
            "Focus on notable patterns, largest categories, and potential savings.\n\n"
            f"Spending data:\n{data_summary}\n\n"
            "Format as a short bulleted list."
        )

        try:
            model = current_app.config.get("GROQ_MODEL", "llama-3.3-70b-versatile")
            logger.info("AI insights request for user_id=%d", user_id)
            response = client.chat.completions.create(
                model=model,
                max_tokens=500,
                messages=[{"role": "user", "content": prompt}],
            )
            insights = response.choices[0].message.content.strip()
            logger.info("AI insights generated for user_id=%d", user_id)
            return insights
        except Exception as exc:
            logger.error("AI insights error: %s", exc)
            return "Unable to generate insights at this time. Please try again later."
