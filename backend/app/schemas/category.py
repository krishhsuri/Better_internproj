"""Category request schemas."""
from marshmallow import Schema, fields, validate


class CreateCategorySchema(Schema):
    """Validates category creation requests."""
    name = fields.String(required=True, validate=validate.Length(min=1, max=100))
    color = fields.String(validate=validate.Regexp(r"^#[0-9a-fA-F]{6}$"), load_default="#6366f1")


class UpdateCategorySchema(Schema):
    """Validates category update requests."""
    name = fields.String(validate=validate.Length(min=1, max=100))
    color = fields.String(validate=validate.Regexp(r"^#[0-9a-fA-F]{6}$"))
