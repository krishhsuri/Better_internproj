"""Auth routes — register and login."""
from flask import Blueprint, request, jsonify

from app.schemas.auth import RegisterSchema, LoginSchema
from app.services.auth_service import AuthService

auth_bp = Blueprint("auth", __name__)

register_schema = RegisterSchema()
login_schema = LoginSchema()


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new user account."""
    data = register_schema.load(request.get_json())
    result = AuthService.register(email=data["email"], name=data["name"], password=data["password"])
    return jsonify(result), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """Authenticate and receive a JWT."""
    data = login_schema.load(request.get_json())
    result = AuthService.login(email=data["email"], password=data["password"])
    return jsonify(result), 200
