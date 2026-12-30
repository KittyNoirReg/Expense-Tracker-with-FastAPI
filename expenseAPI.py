'''
    Expense tracker using FastAPI, SQLite, Pydantic and SQLAlchemy.
    Can add items, delete items, update items, display all items and delete items.
    More features to be added.
'''

# CRUD Operations / HTTPS Requests
# Create / POST
# Read / GET
# Update / PUT
# Delete / DELETE

from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, Float, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from pydantic import BaseModel
from typing import Optional, List

app = FastAPI(title="Expenses Database Using FastAPI")

# Database Setup
engine = create_engine("sqlite:///expenses.db", connect_args={"check_same_thread": False}, echo=True)
LocalSess = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Model (similar to a row in a table)
class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    amount = Column(Float, nullable=False)
    category = Column(String(100), nullable=False)

Base.metadata.create_all(engine)

# Pydantic Models (similar to a Dataclass)
class ExpenseCreate(BaseModel): # inherits BaseModel
    title: str
    amount: float
    category: str

class ExpenseResponse(BaseModel): # protects any private info
    id: int
    title: str
    amount: float
    category: str

    class Config:
        from_attributes = True

def get_db():
    db = LocalSess()
    try:
        yield db
    finally:
        db.close()

# no need for this since FastAPI calls get_db() automatically for every request via Depends(get_db)
# get_db()

# Endpoints
@app.get("/")
def root():
    return {"message": "This is the root"}

# Expense breakdown by category
# Need this above {expense_id} so it does not get implicit int type
@app.get("/expenses/summary")
def get_spending_summary(db: Session = Depends(get_db)):
    # References the category in Expense table and sum the amounts for each category
    q = db.query(Expense.category, func.sum(Expense.amount).label("total"))
    q = q.group_by(Expense.category)
    results = q.all() # .all() returns a list of result rows

    # Loops through result and return the category with its total spending:
    # summary = []
    # for row in results:
    #     summary.append({"category": row.category, "total": round(row.total, 2)})
    # return summary

    # Shorthand:
    return [{"category": row.category, "total": round(row.total, 2)} for row in results]

# Read expense
@app.get("/expenses/{expense_id}", response_model=ExpenseResponse) # GET request
def get_expense(expense_id: int, db: Session = Depends(get_db)): # Endpoint depends on get_db function to return the database
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense: # Checks if the expense doesn't exist, raise error code 404
        raise HTTPException(status_code=404, detail="Expense not found.")
    return expense

# Create expense
@app.post("/expenses/", response_model=ExpenseResponse) # POST request
def create_expense(expense: ExpenseCreate, db: Session = Depends(get_db)): # Creates new Expense
    new_expense = Expense(**expense.model_dump())
    db.add(new_expense)
    db.commit() # Commit data to database
    db.refresh(new_expense)
    return new_expense # Returns the newly created expense

# Update expense
@app.put("/expenses/{expense_id}", response_model=ExpenseResponse)
def update_expense(expense_id: int, expense: ExpenseCreate, db: Session = Depends(get_db)):
    db_expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not db_expense: # Check if expense exists
        raise HTTPException(status_code=404, detail="Expense not found.")

    # For every field and value in expense dictionary, set the attributes for the expense.
    for field, value in expense.model_dump().items():
        setattr(db_expense, field, value)

    # Commit and refresh database, then return it
    db.commit()
    db.refresh(db_expense)
    return db_expense

# Delete expense
@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    db_expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not db_expense: # Check if expense exists
        raise HTTPException(status_code=404, detail="Expense not found.")

    db.delete(db_expense) # Delete the expense
    db.commit()
    return {"message": "Expense deleted."}

# Get all expenses
@app.get("/expenses/", response_model=List[ExpenseResponse])
def get_all_expenses(db: Session = Depends(get_db)):
    return db.query(Expense).all()
