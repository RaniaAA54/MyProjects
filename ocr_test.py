import re
from paddleocr import PaddleOCR
from database import initialize_database, insert_document


def classify_document(text):

    text = text.lower()

    if "receipt" in text:
        return "Receipt"

    if "invoice" in text:
        return "Invoice"

    if "bill" in text:
        return "Bill"

    receipt_indicators = [
        "visa charge",
        "total savings this trip",
        "auth code",
        "change due",
        "cash tender"
    ]

    if any(indicator in text for indicator in receipt_indicators):
        return "Receipt"

    return "Inapplicable Image"

def classify_payment(text):
    text = text.lower()

    if "paid by check" in text or "paid by cheque" in text:
        return "Cheque"

    if "payment method: check" in text or "payment method: cheque" in text:
        return "Cheque"

    if "paid by credit card" in text or "payment method: credit card" in text:
        return "Credit"

    if "paid by debit card" in text or "payment method: debit card" in text:
        return "Debit"

    if "paid by cash" in text or "payment method: cash" in text:
        return "Cash"

    if "visa" in text or "mastercard" in text:
        return "Card"

    return "Unknown"

def extract_vendor(text):

    lines = [line.strip() for line in text.split("\n") if line.strip()]

    print("VENDOR DEBUG:", lines[:5])

    for i, line in enumerate(lines):

        if line.lower() == "from":

            nearby_lines = lines[i + 1:i + 5]

            for j, nearby_line in enumerate(nearby_lines):

                if nearby_line.lower() in [
                    "logo",
                    "receipt",
                    "receipt #",
                    "receipt number"
                ]:
                    continue

                if j > 0 and nearby_lines[j - 1].lower() in [
                    "receipt #",
                    "receipt number"
                ]:
                    continue

                return nearby_line
            
            if lines and lines[0].lower() not in [
                "logo",
                "receipt",
                "receipt #",
                "receipt number"
            ]:
                return lines[0]

    return "Unknown"

def extract_customer(text, texts, boxes):

    customer_labels = [
        "customer name",
        "buyer name",
        "recipient name",
        "payer name",
        "bill to",
        "customer",
        "buyer",
        "recipient",
        "payer"
    ]

    for i, text_item in enumerate(texts):

        if text_item.lower() == "bill to":

            bill_to_box = boxes[i]

            bill_to_x = bill_to_box[0]

            for j in range(i + 1, len(texts)):

                if texts[j].lower() == "ship to":
                    continue

                customer_box = boxes[j]
                customer_x = customer_box[0]

                if abs(customer_x - bill_to_x) < 30:
                    return texts[j]

    return "N/A"

def extract_issue_data(text):
    data_labels = [
            "receipt date",
            "issue date",
            "invoice date",
            "issued on",
            "date"
        ]
     
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    data_pattern = r"\b\d{1,2}/\d{1,2}/\d{4}\b"

    for i, line in enumerate(lines):

        if any(label in line.lower() for label in data_labels):

            match = re.search(data_pattern, line)

            if match:
                return match.group()


            for nearby_line in lines[i + 1:i + 4]:
                match = re.search(data_pattern, nearby_line)

                if match:
                    return match.group()
                
    return "Unknown"

def extract_price_before_tax(text):
    price_labels = [
        "subtotal",
        "sub amount",
        "net amount",
        "amount before tax",
        "price before tax"
    ]

    lines = [line.strip() for line in text.split("\n") if line.strip()]

    price_pattern = r"\$?\d+(?:,\d{3})*(?:\.\d{2})"

    for i, line in enumerate(lines):

        if any(label in line.lower() for label in price_labels):

            for nearby_line in lines[i:i + 6]:

                match = re.search(price_pattern, nearby_line)

                if match:
                    return match.group()

    return "Unknown"

def extract_discount_percentage(text):
    discount_labels = [
        "discount",
        "discount rate",
        "discount percentage"
    ]

    lines = [line.strip() for line in text.split("\n") if line.strip()]

    percentage_pattern = r"\d+(?:\.\d+)?%"

    for i, line in enumerate(lines):
        line_lower = line.lower()

        if line_lower.startswith("discount"):
            if "discount amount" in line_lower:
                continue

            match = re.search(percentage_pattern, line)

            if match:
                return match.group()

            if line_lower == "discount" and i + 1 < len(lines):
                match = re.search(percentage_pattern, lines[i + 1])

                if match:
                    return match.group()

    return "N/A"

def extract_discount(text):
    discount_labels = [
        "discount amount",
        "discounted amount",
        "discount total",
        "less discount"
    ]

    lines = [line.strip() for line in text.split("\n") if line.strip()]

    amount_pattern = r"\$?\d+(?:,\d{3})*(?:\.\d{2})"

    for i, line in enumerate(lines):
        for label in discount_labels:
            if label in line.lower():
                match = re.search(amount_pattern, line)

                if match:
                    return match.group()

                for nearby_line in lines[i + 1:i + 3]:
                    match = re.search(amount_pattern, nearby_line)

                    if match:
                        return match.group()

    discount_percentage = extract_discount_percentage(text)

    if discount_percentage != "N/A":
        price_before_tax = extract_price_before_tax(text)

        if price_before_tax != "Unknown":
            price_before_tax = float(
                price_before_tax.replace("$", "").replace(",", "")
            )

            percentage = float(discount_percentage.replace("%", ""))

            discount_amount = price_before_tax * (percentage / 100)

            return f"{discount_amount:.2f}"

    return "N/A"

def calculate_total_after_discount(text):
    price_before_tax = extract_price_before_tax(text)
    discount_price = extract_discount(text)

    if price_before_tax == "Unknown":
        return "Unknown"

    price_before_tax = float(
        price_before_tax.replace("$", "").replace(",", "")
    )

    if discount_price == "N/A":
        return f"{price_before_tax:.2f}"

    discount_price = float(
        discount_price.replace("$", "").replace(",", "")
    )

    total_after_discount = price_before_tax - discount_price

    return f"{total_after_discount:.2f}"


def extract_tax_percentage(text):
    tax_labels = [
        "sales tax",
        "tax",
        "vat",
        "tax rate",
        "tax percentage"
    ]

    lines = [line.strip() for line in text.split("\n") if line.strip()]

    percentage_pattern = r"\d+(?:\.\d+)?%"

    for i, line in enumerate(lines):

        if any(label in line.lower() for label in tax_labels):

            for nearby_line in lines[i:i + 4]:

                match = re.search(percentage_pattern, nearby_line)

                if match:
                    return match.group()

    return "Unknown"

def extract_tax_amount(text):
    tax_amount_labels = [
        "sales tax",
        "tax amount",
        "tax value",
        "vat amount"
    ]

    lines = [line.strip() for line in text.split("\n") if line.strip()]

    amount_pattern = r"\$?\d+(?:,\d{3})*(?:\.\d{2})(?!\s*%)"

    for i, line in enumerate(lines):
        for label in tax_amount_labels:
            if label in line.lower():
                matches = re.findall(amount_pattern, line)

                if matches:
                    for value in matches:
                        if "%" not in value:
                            return value

                for nearby_line in lines[i + 1:i + 4]:
                    match = re.search(amount_pattern, nearby_line)

                    if match:
                        return match.group()

    tax_percentage = extract_tax_percentage(text)
    total_after_discount = calculate_total_after_discount(text)

    if tax_percentage != "Unknown" and total_after_discount != "Unknown":
        percentage = float(tax_percentage.replace("%", ""))
        total_after_discount = float(
            total_after_discount.replace("$", "").replace(",", "")
        )

        tax_amount = total_after_discount * (percentage / 100)

        return f"{tax_amount:.2f}"

    return "Unknown"

def extract_price_after_tax(text):
    total_labels = [
        "receipt total",
        "invoice total",
        "grand total",
        "gross amount",
        "gross total",
        "after tax",
        "total after tax"
    ]

    lines = [line.strip() for line in text.split("\n") if line.strip()]

    price_pattern = r"\$?\d+(?:,\d{3})*(?:\.\d{2})"

    for i, line in enumerate(lines):

        line_lower = line.lower()

        is_total_line = (
            re.search(r"\btotal\b", line_lower)
            and "subtotal" not in line_lower
            and "total after discount" not in line_lower
        )

        if any(label in line_lower for label in total_labels) or is_total_line:
            match = re.search(price_pattern, line)

            if match:
                return match.group()

            for nearby_line in lines[i + 1:i + 3]:
                match = re.search(price_pattern, nearby_line)

                if match:
                    return match.group()

    return "Unknown"

def validate_total(text):
    total_after_discount = calculate_total_after_discount(text)
    tax_amount = extract_tax_amount(text)
    price_after_tax = extract_price_after_tax(text)

    if (
        total_after_discount == "Unknown"
        or tax_amount == "Unknown"
        or price_after_tax == "Unknown"
    ):
        return "Unknown"

    total_after_discount = float(
        total_after_discount.replace("$", "").replace(",", "")
    )

    tax_amount = float(
        tax_amount.replace("$", "").replace(",", "")
    )

    price_after_tax = float(
        price_after_tax.replace("$", "").replace(",", "")
    )

    calculated_total = total_after_discount + tax_amount

    if abs(calculated_total - price_after_tax) <= 0.01:
        return "Consistent"

    return "Unknown"

def extract_bank(text):
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    bank_keywords = [
        "bank",
        "bank name",
        "issued by"
    ]

    for i, line in enumerate(lines):
        for keyword in bank_keywords:
            if keyword in line.lower():
                value = line.lower().split(keyword, 1)[1].strip(" :,-")

                if value:
                    return value

                for nearby_line in lines[i + 1:i + 3]:
                    if nearby_line:
                       return nearby_line

    return "N/A"

def convert_to_number(value):
    
    if value in ["Unknown", "N/A", None]:
        return None

    return float(
        str(value).replace("$", "").replace(",", "")
    )

ocr = PaddleOCR(lang="en")

result = ocr.predict("test_images/test_receipt3.png")

text = "\n".join(result[0]["rec_texts"])

print("\n--- OCR DETECTED TEXT ---")
print(text)
print("------------------------\n")

texts = result[0]["rec_texts"]
boxes = result[0]["rec_boxes"]

for i, (text_item, box) in enumerate(zip(texts, boxes)):
    if text_item in ["Bill To", "Ship To", "John Smith"]:
        print(i, ":", text_item, "->", box)


document_type = classify_document(text)
payment_type = classify_payment(text)
vendor = extract_vendor(text)
print("EXTRACTED VENDOR:", vendor)
customer = extract_customer(text, texts, boxes)
issue_date = extract_issue_data(text)
price_before_tax = extract_price_before_tax(text)
discount_percentage = extract_discount_percentage(text)
discount_amount = extract_discount(text)
total_after_discount = calculate_total_after_discount(text)
tax_percentage = extract_tax_percentage(text)
tax_amount = extract_tax_amount(text)
price_after_tax = extract_price_after_tax(text)
validation = validate_total(text)
bank = extract_bank(text)


document_data = {
    "document_type": document_type,
    "payment_type": payment_type,
    "vendor": vendor,
    "customer": customer,
    "issue_date": issue_date,
    "price_before_tax": convert_to_number(price_before_tax),
    "discount_percentage": discount_percentage,
    "discount_price": convert_to_number(discount_amount),
    "total_after_discount": convert_to_number(total_after_discount),
    "tax_percentage": tax_percentage,
    "tax_amount": convert_to_number(tax_amount),
    "price_after_tax": convert_to_number(price_after_tax),
    "financial_validation": validation,
    "bank": bank
}


print("Document Type:", document_type)
print("Payment Type:", payment_type)
print("Vendor:", vendor)
print("Customer:", customer)
print("Issue Date:", issue_date)
print("Price Before Tax:", price_before_tax)
print("Discount Percentage:", discount_percentage)
print("Discount Price:", discount_amount)
print("Total After Discount:", total_after_discount)
print("Tax Percentage:", tax_percentage)
print("Tax Amount:", tax_amount)
print("Price After Tax:", price_after_tax)
print("Financial Validation:", validation)
print("Bank:", bank)

initialize_database()

insert_document(document_data)

print("Document saved to database successfully!")