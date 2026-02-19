"""Auth request schemas."""
from marshmallow import Schema, fields, validate


class RegisterSchema(Schema):
    """Validates user registration requests."""
    email = fields.Email(required=True)
    name = fields.String(required=True, validate=validate.Length(min=1, max=150))
    password = fields.String(required=True, validate=validate.Length(min=6, max=128))


class LoginSchema(Schema):
    """Validates user login requests."""
    email = fields.Email(required=True)
    password = fields.String(required=True)
