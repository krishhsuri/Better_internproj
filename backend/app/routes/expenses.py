"""Expense routes — CRUD with filters."""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from decimal import Decimal

from app.schemas.expense import CreateExpenseSchema, UpdateExpenseSchema, ExpenseFilterSchema
from app.services.expense_service import ExpenseService

expenses_bp = Blueprint("expenses", __name__)

create_schema = CreateExpenseSchema()
update_schema = UpdateExpenseSchema()
filter_schema = ExpenseFilterSchema()


@expenses_bp.route("", methods=["GET"])
@jwt_required()
def list_expenses():
    """List expenses with optional category and date filters."""
    user_id = int(get_jwt_identity())
    filters = filter_schema.load(request.args)
    expenses = ExpenseService.list_expenses(
        user_id=user_id,
        category_id=filters.get("category_id"),
        start_date=filters.get("start_date"),
        end_date=filters.get("end_date"),
    )
    return jsonify(expenses), 200


@expenses_bp.route("", methods=["POST"])
@jwt_required()
def create_expense():
    """Create a new expense (AI suggests category automatically)."""
    user_id = int(get_jwt_identity())
    data = create_schema.load(request.get_json())
    expense = ExpenseService.create_expense(
        user_id=user_id,
        amount=Decimal(str(data["amount"])),
        description=data["description"],
        expense_date=data["date"],
        category_id=data.get("category_id"),
    )
    return jsonify(expense), 201


@expenses_bp.route("/<int:expense_id>", methods=["PUT"])
@jwt_required()
def update_expense(expense_id: int):
    """Update an existing expense."""
    user_id = int(get_jwt_identity())
    data = update_schema.load(request.get_json())
    expense = ExpenseService.update_expense(user_id=user_id, expense_id=expense_id, **data)
    return jsonify(expense), 200


@expenses_bp.route("/<int:expense_id>", methods=["DELETE"])
@jwt_required()
def delete_expense(expense_id: int):
    """Delete an expense."""
    user_id = int(get_jwt_identity())
    ExpenseService.delete_expense(user_id=user_id, expense_id=expense_id)
    return jsonify({"message": "Expense deleted"}), 200
