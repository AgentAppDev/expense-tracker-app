from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal
from ..core.auth import get_current_user
from ..core.supabase import get_supabase_client

router = APIRouter(prefix="/expenses", tags=["expenses"])

# Pydantic models
class ExpenseCreate(BaseModel):
    amount: float = Field(..., gt=0, description="Expense amount must be positive")
    category: str = Field(..., pattern="^(Food|Transport|Shopping|Entertainment|Other)$")
    description: Optional[str] = Field(None, max_length=200)
    expense_date: date

class ExpenseUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    category: Optional[str] = Field(None, pattern="^(Food|Transport|Shopping|Entertainment|Other)$")
    description: Optional[str] = Field(None, max_length=200)
    expense_date: Optional[date] = None

class ExpenseResponse(BaseModel):
    id: str
    user_id: str
    amount: float
    category: str
    description: Optional[str]
    expense_date: date
    created_at: datetime
    updated_at: datetime

class CategorySummary(BaseModel):
    category: str
    total: float
    count: int

class MonthSummary(BaseModel):
    month: str
    year: int
    total_expenses: int
    total_amount: float
    category_breakdown: List[CategorySummary]
    top_category: Optional[str]

@router.post("/", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
async def create_expense(expense: ExpenseCreate, user: dict = Depends(get_current_user)):
    """Create a new expense"""
    supabase = get_supabase_client()
    user_id = user["sub"]
    
    result = supabase.table("expenses").insert({
        "user_id": user_id,
        "amount": expense.amount,
        "category": expense.category,
        "description": expense.description,
        "expense_date": expense.expense_date.isoformat()
    }).execute()
    
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to create expense")
    
    return result.data[0]

@router.get("/", response_model=List[ExpenseResponse])
async def get_expenses(
    month: Optional[int] = None,
    year: Optional[int] = None,
    category: Optional[str] = None,
    user: dict = Depends(get_current_user)
):
    """Get all expenses for the current user with optional filters"""
    supabase = get_supabase_client()
    user_id = user["sub"]
    
    query = supabase.table("expenses").select("*").eq("user_id", user_id)
    
    # Apply filters
    if category:
        query = query.eq("category", category)
    
    # Date filtering - if month and year provided
    if month and year:
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)
        
        query = query.gte("expense_date", start_date.isoformat()).lt("expense_date", end_date.isoformat())
    
    result = query.order("expense_date", desc=True).execute()
    
    return result.data

@router.get("/summary/month", response_model=MonthSummary)
async def get_month_summary(
    month: Optional[int] = None,
    year: Optional[int] = None,
    user: dict = Depends(get_current_user)
):
    """Get spending summary for a specific month"""
    supabase = get_supabase_client()
    user_id = user["sub"]
    
    # Default to current month if not specified
    if not month or not year:
        today = date.today()
        month = today.month
        year = today.year
    
    # Get expenses for the month
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)
    
    result = supabase.table("expenses").select("*").eq("user_id", user_id)\
        .gte("expense_date", start_date.isoformat())\
        .lt("expense_date", end_date.isoformat())\
        .execute()
    
    expenses = result.data
    
    # Calculate category breakdown
    categories = ["Food", "Transport", "Shopping", "Entertainment", "Other"]
    category_totals = {cat: {"total": 0.0, "count": 0} for cat in categories}
    
    total_amount = 0.0
    for expense in expenses:
        cat = expense["category"]
        amount = float(expense["amount"])
        category_totals[cat]["total"] += amount
        category_totals[cat]["count"] += 1
        total_amount += amount
    
    category_breakdown = [
        CategorySummary(
            category=cat,
            total=round(data["total"], 2),
            count=data["count"]
        )
        for cat, data in category_totals.items()
    ]
    
    # Find top category
    top_category = None
    if category_breakdown:
        top = max(category_breakdown, key=lambda x: x.total)
        if top.total > 0:
            top_category = top.category
    
    month_names = ["", "January", "February", "March", "April", "May", "June",
                   "July", "August", "September", "October", "November", "December"]
    
    return MonthSummary(
        month=month_names[month],
        year=year,
        total_expenses=len(expenses),
        total_amount=round(total_amount, 2),
        category_breakdown=category_breakdown,
        top_category=top_category
    )

@router.get("/{expense_id}", response_model=ExpenseResponse)
async def get_expense(expense_id: str, user: dict = Depends(get_current_user)):
    """Get a specific expense by ID"""
    supabase = get_supabase_client()
    user_id = user["sub"]
    
    result = supabase.table("expenses").select("*")\
        .eq("id", expense_id)\
        .eq("user_id", user_id)\
        .execute()
    
    if not result.data:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    return result.data[0]

@router.put("/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: str,
    expense: ExpenseUpdate,
    user: dict = Depends(get_current_user)
):
    """Update an existing expense"""
    supabase = get_supabase_client()
    user_id = user["sub"]
    
    # Check if expense exists and belongs to user
    existing = supabase.table("expenses").select("*")\
        .eq("id", expense_id)\
        .eq("user_id", user_id)\
        .execute()
    
    if not existing.data:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    # Build update data
    update_data = {}
    if expense.amount is not None:
        update_data["amount"] = expense.amount
    if expense.category is not None:
        update_data["category"] = expense.category
    if expense.description is not None:
        update_data["description"] = expense.description
    if expense.expense_date is not None:
        update_data["expense_date"] = expense.expense_date.isoformat()
    
    if not update_data:
        return existing.data[0]
    
    result = supabase.table("expenses").update(update_data)\
        .eq("id", expense_id)\
        .eq("user_id", user_id)\
        .execute()
    
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to update expense")
    
    return result.data[0]

@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(expense_id: str, user: dict = Depends(get_current_user)):
    """Delete an expense"""
    supabase = get_supabase_client()
    user_id = user["sub"]
    
    # Check if expense exists and belongs to user
    existing = supabase.table("expenses").select("*")\
        .eq("id", expense_id)\
        .eq("user_id", user_id)\
        .execute()
    
    if not existing.data:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    supabase.table("expenses").delete()\
        .eq("id", expense_id)\
        .eq("user_id", user_id)\
        .execute()
    
    return None
