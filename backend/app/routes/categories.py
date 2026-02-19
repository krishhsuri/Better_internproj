"""Category routes — CRUD for expense categories."""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.schemas.category import CreateCategorySchema, UpdateCategorySchema
from app.services.category_service import CategoryService

categories_bp = Blueprint("categories", __name__)

create_schema = CreateCategorySchema()
update_schema = UpdateCategorySchema()


@categories_bp.route("", methods=["GET"])
@jwt_required()
def list_categories():
    """List all categories for the authenticated user."""
    user_id = int(get_jwt_identity())
    categories = CategoryService.list_categories(user_id)
    return jsonify(categories), 200


@categories_bp.route("", methods=["POST"])
@jwt_required()
def create_category():
    """Create a new category."""
    user_id = int(get_jwt_identity())
    data = create_schema.load(request.get_json())
    category = CategoryService.create_category(user_id=user_id, name=data["name"], color=data.get("color", "#6366f1"))
    return jsonify(category), 201


@categories_bp.route("/<int:category_id>", methods=["PUT"])
@jwt_required()
def update_category(category_id: int):
    """Update an existing category."""
    user_id = int(get_jwt_identity())
    data = update_schema.load(request.get_json())
    category = CategoryService.update_category(user_id=user_id, category_id=category_id, **data)
    return jsonify(category), 200


@categories_bp.route("/<int:category_id>", methods=["DELETE"])
@jwt_required()
def delete_category(category_id: int):
    """Delete a category (only if no expenses reference it)."""
    user_id = int(get_jwt_identity())
    CategoryService.delete_category(user_id=user_id, category_id=category_id)
    return jsonify({"message": "Category deleted"}), 200
