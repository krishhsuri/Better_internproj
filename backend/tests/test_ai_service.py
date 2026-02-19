"""Tests for AIService — all Groq API calls are mocked."""
from unittest.mock import patch, MagicMock

from app.services.ai_service import AIService


class TestAIService:
    """Test AI categorization and insights with mocked API."""

    def test_suggest_category_returns_id(self, app, sample_user, sample_category):
        """When the LLM returns a valid category_id, it should be passed through."""
        with app.app_context():
            mock_message = MagicMock()
            mock_message.content = '{"category_id": ' + str(sample_category.id) + '}'
            mock_choice = MagicMock()
            mock_choice.message = mock_message
            mock_response = MagicMock()
            mock_response.choices = [mock_choice]

            mock_client = MagicMock()
            mock_client.chat.completions.create.return_value = mock_response

            with patch.object(AIService, '_get_client', return_value=mock_client):
                result = AIService.suggest_category(sample_user.id, "Lunch at a deli")
                assert result == sample_category.id

    def test_suggest_category_returns_none_on_no_match(self, app, sample_user, sample_category):
        """When the LLM says no category fits, return None."""
        with app.app_context():
            mock_message = MagicMock()
            mock_message.content = '{"category_id": null}'
            mock_choice = MagicMock()
            mock_choice.message = mock_message
            mock_response = MagicMock()
            mock_response.choices = [mock_choice]

            mock_client = MagicMock()
            mock_client.chat.completions.create.return_value = mock_response

            with patch.object(AIService, '_get_client', return_value=mock_client):
                result = AIService.suggest_category(sample_user.id, "Random stuff")
                assert result is None

    def test_suggest_category_returns_none_on_api_failure(self, app, sample_user, sample_category):
        """When the API call fails, return None gracefully."""
        with app.app_context():
            mock_client = MagicMock()
            mock_client.chat.completions.create.side_effect = Exception("API timeout")

            with patch.object(AIService, '_get_client', return_value=mock_client):
                result = AIService.suggest_category(sample_user.id, "Something")
                assert result is None

    def test_suggest_category_returns_none_when_no_client(self, app, sample_user):
        """When API key is not configured, return None."""
        with app.app_context():
            with patch.object(AIService, '_get_client', return_value=None):
                result = AIService.suggest_category(sample_user.id, "Coffee")
                assert result is None

    def test_generate_insights_fallback_on_failure(self, app, sample_user):
        """When insights generation fails, return a user-friendly message."""
        with app.app_context():
            mock_client = MagicMock()
            mock_client.chat.completions.create.side_effect = Exception("API error")

            with patch.object(AIService, '_get_client', return_value=mock_client):
                result = AIService.generate_insights(sample_user.id, [{"category_name": "Food", "total": 100}])
                assert "Unable to generate" in result

    def test_generate_insights_when_no_data(self, app, sample_user):
        """When there's no spending data, return appropriate message."""
        with app.app_context():
            with patch.object(AIService, '_get_client', return_value=MagicMock()):
                result = AIService.generate_insights(sample_user.id, [])
                assert "No spending data" in result
