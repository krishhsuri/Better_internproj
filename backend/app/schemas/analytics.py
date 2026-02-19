"""Analytics request schemas."""
from marshmallow import Schema, fields


class AnalyticsQuerySchema(Schema):
    """Validates analytics query parameters."""
    start_date = fields.Date()
    end_date = fields.Date()
