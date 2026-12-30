from fastapi.testclient import TestClient
from expenseAPI import app

client = TestClient(app)

# TEST ROOT
def test_root():
    # 1. Send the request
    response = client.get("/")
    
    # 2. Check the result
    assert response.status_code == 200
    assert response.json() == {"message": "This is the root"}

# TEST CREATE EXPENSE
def test_create_expense():
    # 1. Send a POST request with test data
    response = client.post(
        "/expenses/",
        json={"title": "Coffee", "amount": 5.50, "category": "Food"}
    )

    # 2. Check the status code and returned data
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Coffee"
    assert data["amount"] == 5.50
    assert data["category"] == "Food"
    assert "id" in data # Make sure the database assigned an ID

# TEST SPENDING SUMMARY
def test_get_spending_summary():
    response = client.get("/expenses/summary")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list) # Make sure it returns a list

    # Checks if there are items in the list & there is no AssertionError
    if len(data) > 0:
        assert "category" in data[0]
        assert "total" in data[0]

# TEST UPDATE AND DELETE
def test_update_delete_expense():
    # Create a temporary expense
    temp_expense = client.post(
        "/expenses/",
        json={"title": "Vitamin C", "amount": 4.99, "category": "Supplements"}
    )
    expense_id = temp_expense.json()["id"]

    # Update expense
    update_expense = client.put(
        f"/expenses/{expense_id}",
        json={"title": "Chocolates", "amount": 3.35, "category": "Food"}
    )

    # Checks for any error
    assert update_expense.status_code == 200
    assert update_expense.json()["title"] == "Chocolates"
    assert update_expense.json()["amount"] == 3.35
    assert update_expense.json()["category"] == "Food"

    # Delete the temporary expense
    delete_expense = client.delete(f"/expenses/{expense_id}")
    assert delete_expense.status_code == 200
    assert delete_expense.json() == {"message": "Expense deleted."}

    # Check status code for 404 when getting, check if delete
    get_expense = client.get(f"/expenses/{expense_id}")
    assert get_expense.status_code == 404

# TEST GET ALL
def test_get_all():
    response = client.get("/expenses/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
