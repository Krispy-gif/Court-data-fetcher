import io
import re
from PIL import Image
import pytesseract
from playwright.sync_api import sync_playwright

from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app

from .models import QueryLog

# Ensure you have Tesseract installed and configured
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

bp = Blueprint('main', __name__)

# --- Helper function for CAPTCHA solving using OCR ---
def solve_captcha(page):
    """
    Attempts to solve the mathematical CAPTCHA on the page using OCR.
    """
    max_retries = 3

    for i in range(max_retries):
        try:
            print(f"Attempting to solve CAPTCHA, retry {i + 1}/{max_retries}...")
            
            captcha_image_element = page.locator('#imgCaptcha')
            captcha_image_element.wait_for(state="visible", timeout=30000)

            img_bytes = captcha_image_element.screenshot()
            img = Image.open(io.BytesIO(img_bytes))
            
            captcha_text = pytesseract.image_to_string(img, config='--psm 6').strip()
            
            if not re.match(r'^\d+\s*[+\-*/]\s*\d+$', captcha_text):
                print(f"OCR failed to parse math expression: '{captcha_text}'. Retrying with a new CAPTCHA...")
                page.reload()
                continue
            
            answer = str(eval(captcha_text))
            
            print(f"CAPTCHA text: '{captcha_text}', Answer: {answer}")
            return answer

        except Exception as e:
            print(f"An error occurred during CAPTCHA solving: {e}. Retrying...")
            page.reload()
            
    raise RuntimeError("Failed to solve CAPTCHA after multiple retries.")


@bp.route('/')
def index():
    return render_template('index.html')


@bp.route('/search', methods=['POST'])
def search_case():
    case_type = request.form['case_type']
    case_number = request.form['case_number']
    filing_year = request.form['filing_year']
    court_complex = request.form['court_complex']

    try:
        with sync_playwright() as p:
            # Launch a non-headless browser for debugging
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            
            page.goto("https://chandigarh.dcourts.gov.in/case-status-search-by-case-number/")

            # Wait for network activity to be idle
            page.wait_for_load_state('networkidle', timeout=30000)

            # --- USING RESILIENT SELECTORS BASED ON LABELS ---
            # Wait for the form fields to be visible using new selectors
            court_complex_locator = page.locator('label:has-text("Court Complex") + select')
            case_type_locator = page.locator('label:has-text("Case Type") + select')
            case_no_locator = page.locator('label:has-text("Case Number") + input')
            filing_year_locator = page.locator('label:has-text("Year") + input')
            captcha_input_locator = page.locator('label:has-text("Enter Captcha Code Here") + input')
            search_button_locator = page.locator('input[value="Search"]')

            court_complex_locator.wait_for(state='visible', timeout=30000)
            case_type_locator.wait_for(state='visible', timeout=30000)
            case_no_locator.wait_for(state='visible', timeout=30000)
            filing_year_locator.wait_for(state='visible', timeout=30000)
            captcha_input_locator.wait_for(state='visible', timeout=30000)
            
            captcha_answer = solve_captcha(page)
            
            court_complex_locator.select_option(value=court_complex)
            case_type_locator.select_option(value=case_type)
            case_no_locator.fill(case_number)
            filing_year_locator.fill(filing_year)
            captcha_input_locator.fill(captcha_answer)
            
            search_button_locator.click()
            
            try:
                page.wait_for_selector('div.table-responsive', timeout=30000)
                
                scraped_data = {}

                first_row = page.locator('div.table-responsive tbody tr').first
                if first_row:
                    cells = first_row.locator('td')
                    scraped_data['serial_number'] = cells.nth(0).text_content().strip()
                    scraped_data['case_info'] = cells.nth(1).text_content().strip()
                    scraped_data['petitioner_respondent'] = cells.nth(2).text_content().strip()
                else:
                    scraped_data['message'] = 'No cases found for the given details.'
                    
                new_log = QueryLog(
                    case_type=case_type,
                    case_number=case_number,
                    filing_year=filing_year,
                    court_complex=court_complex,
                    raw_response=page.content()
                )
                current_app.db_session.add(new_log)
                current_app.db_session.commit()
                
                browser.close()
                return render_template('results.html', data=scraped_data)
                
            except TimeoutError:
                error_element = page.locator('.table-responsive')
                if error_element:
                    error_text = error_element.text_content().strip()
                    flash(error_text)
                else:
                    flash('Case not found or invalid details.')
                browser.close()
                return redirect(url_for('main.index'))

    except Exception as e:
        flash(f"An unexpected error occurred: {e}")
        return redirect(url_for('main.index'))