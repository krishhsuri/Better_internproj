"""Expense request schemas."""
from marshmallow import Schema, fields, validate


class CreateExpenseSchema(Schema):
    """Validates expense creation requests."""
    amount = fields.Float(required=True, validate=validate.Range(min=0.01))
    description = fields.String(required=True, validate=validate.Length(min=1, max=500))
    date = fields.Date(required=True)
    category_id = fields.Integer(allow_none=True, load_default=None)


class UpdateExpenseSchema(Schema):
    """Validates expense update requests."""
    amount = fields.Float(validate=validate.Range(min=0.01))
    description = fields.String(validate=validate.Length(min=1, max=500))
    date = fields.Date()
    category_id = fields.Integer(allow_none=True)


class ExpenseFilterSchema(Schema):
    """Validates expense list query parameters."""
    category_id = fields.Integer()
    start_date = fields.Date()
    end_date = fields.Date()
