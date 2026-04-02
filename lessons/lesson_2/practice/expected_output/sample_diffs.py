"""Sample PR diffs for testing the code reviewer."""

SIMPLE_REFACTOR_DIFF = '''
diff --git a/utils/helpers.py b/utils/helpers.py
index 1a2b3c4..5d6e7f8 100644
--- a/utils/helpers.py
+++ b/utils/helpers.py
@@ -1,15 +1,15 @@
-def calcTotalPrice(items, tax):
-    """Calculate total price for items."""
-    subtotal = 0
-    for item in items:
-        subtotal += item["price"] * item["qty"]
-    taxAmount = subtotal * tax
-    return subtotal + taxAmount
+def calculate_total_price(items: list[dict], tax_rate: float) -> float:
+    """Calculate total price for items including tax."""
+    subtotal = sum(item["price"] * item["quantity"] for item in items)
+    tax_amount = subtotal * tax_rate
+    return subtotal + tax_amount


-def fmtCurrency(amount):
-    return "$" + str(round(amount, 2))
+def format_currency(amount: float) -> str:
+    """Format a numeric amount as USD currency string."""
+    return f"${amount:,.2f}"
'''

USER_DELETION_DIFF = '''
diff --git a/api/routes/users.py b/api/routes/users.py
index a1b2c3d..e4f5g6h 100644
--- a/api/routes/users.py
+++ b/api/routes/users.py
@@ -1,5 +1,8 @@
 from fastapi import APIRouter, Depends, HTTPException
+from sqlalchemy import text
 from db import get_session
+from auth import get_current_user
+import logging

 router = APIRouter()

@@ -10,3 +13,42 @@ async def get_user(user_id: int, session=Depends(get_session)):
     if not user:
         raise HTTPException(status_code=404, detail="User not found")
     return user
+
+
+@router.delete("/users/{user_id}")
+async def delete_user(user_id: int, session=Depends(get_session)):
+    """Delete a user and all associated data."""
+    query = text(f"SELECT * FROM users WHERE id = {user_id}")
+    result = session.execute(query)
+    user = result.fetchone()
+
+    if not user:
+        raise HTTPException(status_code=404, detail="User not found")
+
+    # Delete associated records
+    session.execute(text(f"DELETE FROM user_sessions WHERE user_id = {user_id}"))
+    session.execute(text(f"DELETE FROM user_preferences WHERE user_id = {user_id}"))
+    session.execute(text(f"DELETE FROM users WHERE id = {user_id}"))
+    session.commit()
+
+    logging.info(f"Deleted user {user_id}")
+    return {"status": "deleted", "user_id": user_id}
+
+
+@router.put("/users/{user_id}")
+async def update_user(user_id: int, data: dict, session=Depends(get_session)):
+    """Update user details."""
+    user = session.execute(
+        text(f"SELECT * FROM users WHERE id = {user_id}")
+    ).fetchone()
+
+    if not user:
+        raise HTTPException(status_code=404, detail="User not found")
+
+    for key, value in data.items():
+        session.execute(
+            text(f"UPDATE users SET {key} = \\'{value}\\' WHERE id = {user_id}")
+        )
+    session.commit()
+    return {"status": "updated"}
'''

DOCS_ONLY_DIFF = '''
diff --git a/README.md b/README.md
index 1234567..89abcde 100644
--- a/README.md
+++ b/README.md
@@ -1,8 +1,12 @@
 # MyProject

-A web application.
+A web application for managing user accounts and preferences.

 ## Installation

-Run `pip install`.
+```bash
+pip install -r requirements.txt
+```
+
+## Configuration
+
+Copy `.env.example` to `.env` and fill in the required values.
+See [Configuration Guide](docs/configuration.md) for details.
'''
