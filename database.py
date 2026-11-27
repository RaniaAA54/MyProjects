import sqlite3
import os


def initialize_database():

    print("Database location:", os.path.abspath("invoices.db"))

    connection = sqlite3.connect("invoices.db")

    connection.execute("""
     CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        document_type TEXT NOT NULL,
        payment_type TEXT,
        vendor TEXT,
        customer TEXT,
        issue_date TEXT,
        price_before_tax REAL,
        discount_percentage TEXT,
        discount_price REAL,
        total_after_discount REAL,
        tax_percentage TEXT,
        tax_amount REAL,
        price_after_tax REAL,
        financial_validation TEXT,
        bank TEXT
    )
    """)

    connection.commit()

    columns = [
      column[1]
      for column in connection.execute(
        "PRAGMA table_info(documents)"
      ).fetchall()
    ]

    if "tax_ampunt" in columns and "tax_amount" not in columns:
       connection.execute(
        "ALTER TABLE documents RENAME COLUMN tax_ampunt TO tax_amount"
    )
       connection.commit()
       print("Corrected the tax column name.")


    columns = [
     column[1]
     for column in connection.execute(
        "PRAGMA table_info(documents)"
    ).fetchall()
  ]

    if "tax_amount" not in columns:
      connection.execute(
        "ALTER TABLE documents ADD COLUMN tax_amount REAL"
      )
      connection.commit()
      print("Added missing documents ADD COLUMN tax_amount REAL")

    
    connection.close()

def insert_document(data):
    connection = sqlite3.connect("invoices.db")

    connection.execute("""
        INSERT INTO documents (
            document_type,
            payment_type,
            vendor,
            customer,
            issue_date,
            price_before_tax,
            discount_percentage,
            discount_price,
            total_after_discount,
            tax_percentage,
            tax_amount,
            price_after_tax,
            financial_validation,
            bank
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["document_type"],
        data["payment_type"],
        data["vendor"],
        data["customer"],
        data["issue_date"],
        data["price_before_tax"],
        data["discount_percentage"],
        data["discount_price"],
        data["total_after_discount"],
        data["tax_percentage"],
        data["tax_amount"],
        data["price_after_tax"],
        data["financial_validation"],
        data["bank"]
    ))

    connection.commit()
    connection.close()     

if __name__ == "__main__":
   
   initialize_database()

   connection = sqlite3.connect("invoices.db")

   cursor = connection.execute("PRAGMA table_info(documents)")
   
   print("Document columns:")
   for column in cursor.fetchall():
      print(column[1])

   cursor = connection.execute("""
       SELECT vendor, customer, price_after_tax
       FROM documents
    """)

   print("Saved receipts:")
   for row in cursor.fetchall():
      print(row)

   connection.close()

   print("Documents table created successfully!")