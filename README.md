# Invoice & Receipt Classification and Information Extraction

An independent Python project that uses Optical Character Recognition (OCR) to process invoice and receipt images, identify document information, and store extracted data in an SQLite database.

## Overview

This project was developed independently from scratch to explore document processing, OCR technology, data extraction, and database management.

Using PaddleOCR, the system processes invoice and receipt images and extracts relevant information. The extracted data is organized and stored in an SQLite database, making it easier to manage and retrieve document records.

## Features

- **OCR Integration:** Uses PaddleOCR to recognize and extract text from invoice and receipt images.
- **Document Classification:** Identifies documents as invoices or receipts.
- **Information Extraction:** Extracts relevant document fields, including vendor and customer details, dates, financial amounts, and payment information.
- **Database Management:** Stores extracted document information in an SQLite database.
- **Financial Data Validation:** Includes validation of extracted financial information.
- **Structured Data Storage:** Organizes extracted information into database records for easier access and management.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| PaddleOCR | Optical Character Recognition and text extraction |
| SQLite | Database storage and management |
| SQL | Database operations and data management |

## Project Structure

```text
Invoice-Receipt-Classification/
│
├── database.py          # Database operations
├── ocr_test.py          # OCR processing and testing
├── test_images/         # Sample invoice and receipt images
├── invoices.db          # Local SQLite database (not committed)
├── .gitignore           # Excludes local and sensitive files
└── README.md
```

## How It Works

1. **Input:** Invoice and receipt images are provided as input.
2. **Text Recognition:** PaddleOCR processes the images and recognizes their text.
3. **Information Extraction:** Relevant document details are extracted and organized into structured fields.
4. **Classification:** The document is identified as an invoice or receipt.
5. **Validation:** Extracted financial information is checked through the project's validation logic.
6. **Storage:** The resulting information is stored in an SQLite database.

## Getting Started

### Prerequisites

- Python 3
- pip
- PaddleOCR and its required dependencies

### Installation

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Navigate to the project directory:

```bash
cd Invoice-Receipt-Classification
```

3. Install the required dependencies.

Install PaddleOCR and its compatible dependencies by following the official installation instructions:

https://www.paddleocr.ai/

4. Run the OCR processing script:

```bash
python ocr_test.py
```

5. Use the database script to initialize or interact with the SQLite database, according to its implementation:

```bash
python database.py
```

## Example Output

The system extracts structured information from invoice and receipt images.

Example fields include:

- Document Type
- Payment Type
- Vendor
- Customer
- Document Date
- Financial Amounts
- Tax Amount
- Bank or Payment Information
- Financial Validation Result

## What I Learned

Through this project, I gained practical experience in:

- Integrating OCR technology into a Python application.
- Processing and extracting information from document images.
- Working with structured and unstructured data.
- Designing and managing relational databases using SQLite.
- Writing SQL queries and managing database records.
- Implementing data extraction and financial validation logic.
- Debugging and testing a complete document-processing workflow.

## Future Improvements

Potential areas for further development include:

- Improving OCR accuracy across different document layouts.
- Supporting a wider variety of invoice and receipt formats.
- Improving the handling of missing or incorrectly recognized fields.
- Developing a graphical user interface for easier document processing.
- Expanding document classification and validation capabilities.

## Author

Developed independently as a personal Computer Science project.

**Technologies:** Python | PaddleOCR | SQLite | SQL
