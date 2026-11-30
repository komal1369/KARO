import re

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent import understand_command

from typing import Optional
from pydantic import BaseModel

from database import get_db_connection

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "KARO backend is running 🚀"}

@app.post("/customers")
def add_customer(name: str, phone: str = None):
    connection = get_db_connection()

    cursor = connection.execute(
        "INSERT INTO customers (name, phone) VALUES (?, ?)",
        (name, phone)
    )

    connection.commit()

    customer_id = cursor.lastrowid

    connection.close()

    return {
        "message": "Customer added successfully",
        "customer_id": customer_id,
        "name": name
    }

@app.post("/transactions")
def add_transaction(
    customer_id: int,
    transaction_type: str,
    amount: float,
    description: str = None
):
    connection = get_db_connection()

    cursor = connection.execute(
        """
        INSERT INTO transactions
        (customer_id, type, amount, description)
        VALUES (?, ?, ?, ?)
        """,
        (customer_id, transaction_type, amount, description)
    )

    connection.commit()

    transaction_id = cursor.lastrowid

    connection.close()

    return {
        "message": "Transaction added successfully",
        "transaction_id": transaction_id,
        "customer_id": customer_id,
        "type": transaction_type,
        "amount": amount
    }

@app.get("/transactions")
def get_all_transactions():

    connection = get_db_connection()

    transactions = connection.execute(
        """
        SELECT
            transactions.id,
            customers.name AS customer,
            transactions.type,
            transactions.amount,
            transactions.description,
            transactions.created_at
        FROM transactions
        JOIN customers
        ON transactions.customer_id = customers.id
        ORDER BY transactions.created_at DESC
        """
    ).fetchall()

    connection.close()

    return {
        "transactions": [dict(transaction) for transaction in transactions]
    }


@app.get("/customers/{customer_id}/balance")
def get_customer_balance(customer_id: int):
    connection = get_db_connection()

    customer = connection.execute(
        "SELECT name FROM customers WHERE id = ?",
        (customer_id,)
    ).fetchone()

    if customer is None:
        connection.close()
        return {"error": "Customer not found"}

    result = connection.execute(
        """
        SELECT
            COALESCE(SUM(
                CASE
                    WHEN type = 'Credit' THEN amount
                    WHEN type = 'Payment' THEN -amount
                    ELSE 0
                END
            ), 0) AS outstanding
        FROM transactions
        WHERE customer_id = ?
        """,
        (customer_id,)
    ).fetchone()

    connection.close()

    return {
        "customer": customer["name"],
        "outstanding": result["outstanding"]
    }

@app.get("/customers/{customer_id}/transactions")
def get_customer_transactions(customer_id: int):
    connection = get_db_connection()

    customer = connection.execute(
        "SELECT name FROM customers WHERE id = ?",
        (customer_id,)
    ).fetchone()

    if customer is None:
        connection.close()
        return {"error": "Customer not found"}

    transactions = connection.execute(
        """
        SELECT id, type, amount, description, created_at
        FROM transactions
        WHERE customer_id = ?
        ORDER BY created_at DESC
        """,
        (customer_id,)
    ).fetchall()

    connection.close()

    return {
        "customer": customer["name"],
        "transactions": [dict(transaction) for transaction in transactions]
    }

class Command(BaseModel):
    intent: str
    customer: Optional[str] = None
    amount: Optional[float] = None
    item: Optional[str] = None
    quantity: Optional[float] = None
    period: Optional[str] = None


@app.post("/commands")
def process_command(command: str):

    # Payment command
    payment_match = re.search(
        r"(?i)([a-zA-Z]+)\s+ne\s+(\d+)\s+rupaye\s+de\s+diye",
        command
    )

    if payment_match:
        customer_name = payment_match.group(1)
        amount = float(payment_match.group(2))
        transaction_type = "Payment"

    else:
        # Credit command
        credit_match = re.search(
            r"(?i)([a-zA-Z]+)\s+ne\s+(\d+)\s+rupaye\s+ka\s+udhaar\s+liya",
            command
        )

        if credit_match:
            customer_name = credit_match.group(1)
            amount = float(credit_match.group(2))
            transaction_type = "Credit"

        else:
            return {"error": "Could not understand the command"}

    connection = get_db_connection()

    customer = connection.execute(
        "SELECT id, name FROM customers WHERE LOWER(name) = LOWER(?)",
        (customer_name,)
    ).fetchone()

    if customer is None:
        connection.close()
        return {"error": "Customer not found"}

    description = (
        f"Payment received from {customer['name']}"
        if transaction_type == "Payment"
        else f"Credit added for {customer['name']}"
    )

    connection.execute(
        """
        INSERT INTO transactions
        (customer_id, type, amount, description)
        VALUES (?, ?, ?, ?)
        """,
        (
            customer["id"],
            transaction_type,
            amount,
            description
        )
    )

    connection.commit()

    result = connection.execute(
        """
        SELECT COALESCE(SUM(
            CASE
                WHEN type = 'Credit' THEN amount
                WHEN type = 'Payment' THEN -amount
                ELSE 0
            END
        ), 0) AS outstanding
        FROM transactions
        WHERE customer_id = ?
        """,
        (customer["id"],)
    ).fetchone()

    connection.close()

    return {
        "message": (
            "Payment recorded successfully"
            if transaction_type == "Payment"
            else "Credit recorded successfully"
        ),
        "customer": customer["name"],
        "type": transaction_type,
        "amount": amount,
        "outstanding": result["outstanding"]
    }

@app.post("/commands/execute")
def execute_command(command: Command):

    # --------------------------------------------------
    # CHECK SUPPORTED INTENTS
    # --------------------------------------------------

    if command.intent not in [
        "ADD_PAYMENT",
        "ADD_CREDIT",
        "GET_BALANCE",
        "GET_TRANSACTIONS",
        "ADD_INVENTORY",
        "GET_INVENTORY",
        "ADD_SALE",
        "GET_SALES"
    ]:
        return {"error": "Unsupported intent"}

    connection = get_db_connection()

    # --------------------------------------------------
    # GET BALANCE
    # --------------------------------------------------

    if command.intent == "GET_BALANCE":

        customer = connection.execute(
            """
            SELECT id, name
            FROM customers
            WHERE LOWER(name) = LOWER(?)
            """,
            (command.customer,)
        ).fetchone()

        if customer is None:
            connection.close()
            return {"error": "Customer not found"}

        result = connection.execute(
            """
            SELECT COALESCE(SUM(
                CASE
                    WHEN type = 'Credit' THEN amount
                    WHEN type = 'Payment' THEN -amount
                    ELSE 0
                END
            ), 0) AS outstanding
            FROM transactions
            WHERE customer_id = ?
            """,
            (customer["id"],)
        ).fetchone()

        connection.close()

        return {
            "message": "Balance retrieved successfully",
            "customer": customer["name"],
            "outstanding": result["outstanding"]
        }

    # --------------------------------------------------
    # GET TRANSACTIONS
    # --------------------------------------------------

    if command.intent == "GET_TRANSACTIONS":

        customer = connection.execute(
            """
            SELECT id, name
            FROM customers
            WHERE LOWER(name) = LOWER(?)
            """,
            (command.customer,)
        ).fetchone()

        if customer is None:
            connection.close()
            return {"error": "Customer not found"}

        transactions = connection.execute(
            """
            SELECT id, type, amount, description, created_at
            FROM transactions
            WHERE customer_id = ?
            ORDER BY created_at DESC
            """
        , (customer["id"],)).fetchall()

        connection.close()

        return {
            "message": "Transaction history retrieved successfully",
            "customer": customer["name"],
            "transactions": [dict(transaction) for transaction in transactions]
        }

    # --------------------------------------------------
    # ADD INVENTORY
    # --------------------------------------------------

    if command.intent == "ADD_INVENTORY":

        if command.item is None or command.quantity is None:
            connection.close()

            return {
                "error": "Item and quantity are required"
            }

        existing_item = connection.execute(
            """
            SELECT id, item, quantity
            FROM inventory
            WHERE LOWER(item) = LOWER(?)
            """,
            (command.item,)
        ).fetchone()

        if existing_item is None:

            connection.execute(
                """
                INSERT INTO inventory (item, quantity)
                VALUES (?, ?)
                """,
                (command.item, command.quantity)
            )

            new_quantity = command.quantity

        else:

            new_quantity = (
                existing_item["quantity"] + command.quantity
            )

            connection.execute(
                """
                UPDATE inventory
                SET quantity = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (
                    new_quantity,
                    existing_item["id"]
                )
            )

        connection.commit()
        connection.close()

        return {
            "message": "Inventory updated successfully",
            "item": command.item,
            "quantity_added": command.quantity,
            "current_quantity": new_quantity
        }

    # --------------------------------------------------
    # GET INVENTORY
    # --------------------------------------------------

    if command.intent == "GET_INVENTORY":

        if command.item is None:
            connection.close()

            return {
                "error": "Item is required"
            }

        item = connection.execute(
            """
            SELECT item, quantity, updated_at
            FROM inventory
            WHERE LOWER(item) = LOWER(?)
            """,
            (command.item,)
        ).fetchone()

        if item is None:
            connection.close()

            return {
                "error": "Item not found"
            }

        connection.close()

        return {
            "message": "Inventory retrieved successfully",
            "item": item["item"],
            "quantity": item["quantity"],
            "updated_at": item["updated_at"]
        }

    # --------------------------------------------------
    # ADD SALE
    # --------------------------------------------------

    if command.intent == "ADD_SALE":

        if command.amount is None:
            connection.close()

            return {
                "error": "Sale amount is required"
            }

        cursor = connection.execute(
            """
            INSERT INTO sales (amount, description)
            VALUES (?, ?)
            """,
            (
                command.amount,
                "Sale recorded through KARO"
            )
        )

        connection.commit()

        sale_id = cursor.lastrowid

        connection.close()

        return {
            "message": "Sale recorded successfully",
            "sale_id": sale_id,
            "amount": command.amount
        }

    # --------------------------------------------------
    # GET SALES
    # --------------------------------------------------

    if command.intent == "GET_SALES":

        period = (command.period or "").lower()

        if period == "today":

            result = connection.execute(
                """
                SELECT
                    COALESCE(SUM(amount), 0) AS total_sales,
                    COUNT(*) AS number_of_sales
                FROM sales
                WHERE DATE(
                    created_at,
                    '+5 hours',
                    '+30 minutes'
                )
                =
                DATE(
                    'now',
                    '+5 hours',
                    '+30 minutes'
                )
                """
            ).fetchone()

            connection.close()

            return {
                "message": "Today's sales retrieved successfully",
                "total_sales": result["total_sales"],
                "number_of_sales": result["number_of_sales"]
            }

        connection.close()

        return {
            "message": "Sales period not supported yet",
            "period": command.period
        }

    # --------------------------------------------------
    # ADD PAYMENT / ADD CREDIT
    # --------------------------------------------------

    customer = connection.execute(
        """
        SELECT id, name
        FROM customers
        WHERE LOWER(name) = LOWER(?)
        """,
        (command.customer,)
    ).fetchone()

    # If customer does not exist:
    # - ADD_CREDIT → create the customer
    # - ADD_PAYMENT → return customer not found
    if customer is None:

        if command.intent == "ADD_CREDIT":

            cursor = connection.execute(
                """
                INSERT INTO customers (name)
                VALUES (?)
                """,
                (command.customer,)
            )

            customer = {
                "id": cursor.lastrowid,
                "name": command.customer
            }

        else:
            connection.close()
            return {
                "error": "Customer not found"
            }

    transaction_type = (
        "Payment"
        if command.intent == "ADD_PAYMENT"
        else "Credit"
    )

    description = (
        f"Payment received from {customer['name']}"
        if transaction_type == "Payment"
        else f"Credit added for {customer['name']}"
    )

    connection.execute(
        """
        INSERT INTO transactions
        (customer_id, type, amount, description)
        VALUES (?, ?, ?, ?)
        """,
        (
            customer["id"],
            transaction_type,
            command.amount,
            description
        )
    )

    connection.commit()

    # Calculate updated outstanding balance
    result = connection.execute(
        """
        SELECT COALESCE(SUM(
            CASE
                WHEN type = 'Credit' THEN amount
                WHEN type = 'Payment' THEN -amount
                ELSE 0
            END
        ), 0) AS outstanding
        FROM transactions
        WHERE customer_id = ?
        """,
        (customer["id"],)
    ).fetchone()

    connection.close()

    return {
        "message": (
            "Payment executed successfully"
            if transaction_type == "Payment"
            else "Credit executed successfully"
        ),
        "customer": customer["name"],
        "type": transaction_type,
        "amount": command.amount,
        "outstanding": result["outstanding"]
    }
 

@app.post("/commands/ai")
def ai_command(command: str):
    structured_command = understand_command(command)

    parsed_command = Command(**structured_command)

    result = execute_command(parsed_command)

    return result


@app.get("/inventory")
def get_all_inventory():

    connection = get_db_connection()

    inventory = connection.execute(
        """
        SELECT id, item, quantity
        FROM inventory
        ORDER BY item
        """
    ).fetchall()

    connection.close()

    return {
        "inventory": [dict(item) for item in inventory]
    }

@app.post("/inventory")
def add_inventory(item: str, quantity: float):

    connection = get_db_connection()

    existing_item = connection.execute(
        """
        SELECT id, item, quantity
        FROM inventory
        WHERE LOWER(item) = LOWER(?)
        """,
        (item,)
    ).fetchone()

    if existing_item is None:

        connection.execute(
            """
            INSERT INTO inventory (item, quantity)
            VALUES (?, ?)
            """,
            (item, quantity)
        )

        connection.commit()

        new_quantity = quantity

    else:

        new_quantity = existing_item["quantity"] + quantity

        connection.execute(
            """
            UPDATE inventory
            SET quantity = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (new_quantity, existing_item["id"])
        )

        connection.commit()

    connection.close()

    return {
        "message": "Inventory updated successfully",
        "item": item,
        "quantity_added": quantity,
        "current_quantity": new_quantity
    }


@app.get("/inventory/{item}")
def get_inventory(item: str):

    connection = get_db_connection()

    result = connection.execute(
        """
        SELECT item, quantity, updated_at
        FROM inventory
        WHERE LOWER(item) = LOWER(?)
        """,
        (item,)
    ).fetchone()

    connection.close()

    if result is None:
        return {
            "error": "Item not found"
        }

    return {
        "item": result["item"],
        "quantity": result["quantity"],
        "updated_at": result["updated_at"]
    }




@app.post("/sales")
def add_sale(
    amount: float,
    description: str = None
):

    connection = get_db_connection()

    cursor = connection.execute(
        """
        INSERT INTO sales (amount, description)
        VALUES (?, ?)
        """,
        (amount, description)
    )

    connection.commit()

    sale_id = cursor.lastrowid

    connection.close()

    return {
        "message": "Sale recorded successfully",
        "sale_id": sale_id,
        "amount": amount,
        "description": description
    }


@app.get("/sales/today")
def get_today_sales():

    connection = get_db_connection()

    result = connection.execute(
        """
        SELECT
            COALESCE(SUM(amount), 0) AS total_sales,
            COUNT(*) AS number_of_sales
        FROM sales
        WHERE DATE(created_at) = DATE('now', 'localtime')
        """
    ).fetchone()

    connection.close()

    return {
        "message": "Today's sales retrieved successfully",
        "total_sales": result["total_sales"],
        "number_of_sales": result["number_of_sales"]
    }