# Court-Data Fetcher & Mini-Dashboard

This project is a small web application that scrapes case metadata and the latest orders from the Delhi High Court website.

## Court Chosen

The application targets the **Delhi High Court** (https://delhihighcourt.nic.in/app/get-case-type-status).

## Setup Instructions

### Prerequisites
1.  Python 3.8+
2.  Google Tesseract OCR engine installed on your system.
    * **Ubuntu:** `sudo apt install tesseract-ocr`
    * **macOS:** `brew install tesseract`
    * **Windows:** Download installer from [Tesseract GitHub](https://github.com/UB-Mannheim/tesseract/wiki).
3.  Ensure your system has a web browser (Chromium, Firefox, or WebKit) installed. Playwright can install these for you.

### Steps
1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/your-username/court-data-fetcher.git](https://github.com/your-username/court-data-fetcher.git)
    cd court-data-fetcher
    ```
2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use: venv\Scripts\activate
    ```
3.  **Install Python dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
4.  **Install Playwright's browser dependencies:**
    ```bash
    playwright install
    ```
5.  **Set up environment variables:**
    Create a `.env` file in the project root with a secret key.
    ```env
    # .env
    SECRET_KEY=a_secure_random_string
    ```
6.  **Run the application:**
    ```bash
    python run.py
    ```
The application will be accessible at `http://127.0.0.1:5000`.

## CAPTCHA Strategy

This application programmatically bypasses the mathematical CAPTCHA on the Delhi High Court's website. It uses the following approach:
1.  **Playwright** takes a screenshot of the CAPTCHA image.
2.  The **Pillow** library loads the image into memory.
3.  **Pytesseract** (a Python wrapper for the Tesseract OCR engine) reads the mathematical expression from the image.
4.  The expression is safely evaluated using Python's `eval()` function.
5.  The calculated answer is automatically filled into the CAPTCHA field.

This method avoids manual user intervention and any third-party solving services.

## Deliverables

-   **Code Repo:** This repository contains the complete source code.
-   **README:** This file documents the project, setup, and CAPTCHA strategy.
-   **Demo Video:** A screen-capture video demonstrating the end-to-end flow is a required deliverable.