import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
import time
import json
import re
from datetime import datetime, date
from typing import Dict, List, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CourtScraper:
    """
    Main scraper class for Indian court portals
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.driver = None
        
    def setup_driver(self, headless=True):
        """Setup Chrome WebDriver with options"""
        chrome_options = Options()
        if headless:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        return self.driver
    
    def close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def get_court_portal_url(self, state: str, district: str, court_type: str = "District") -> str:
        """
        Get the appropriate court portal URL based on state and district
        """
        # This is a simplified mapping - in reality, you'd need a comprehensive database
        court_urls = {
            "Delhi": {
                "District": "https://delhicourts.nic.in/",
                "High Court": "https://delhihighcourt.nic.in/"
            },
            "Maharashtra": {
                "District": "https://ecourts.gov.in/ecourts_home/",
                "High Court": "https://bombayhighcourt.nic.in/"
            },
            "Karnataka": {
                "District": "https://ecourts.gov.in/ecourts_home/",
                "High Court": "https://karnatakajudiciary.kar.nic.in/"
            },
            "Tamil Nadu": {
                "District": "https://ecourts.gov.in/ecourts_home/",
                "High Court": "https://www.madrashighcourt.nic.in/"
            }
        }
        
        return court_urls.get(state, {}).get(court_type, "https://ecourts.gov.in/ecourts_home/")
    
    def search_case(self, case_number: str, case_year: int, case_type: str, 
                   state: str, district: str) -> Dict:
        """
        Search for a case in the court portal
        """
        try:
            # Setup driver
            self.setup_driver()
            
            # Get court portal URL
            portal_url = self.get_court_portal_url(state, district)
            logger.info(f"Accessing court portal: {portal_url}")
            
            # Navigate to portal
            self.driver.get(portal_url)
            time.sleep(3)
            
            # Find and fill search form
            case_data = self._fill_search_form(case_number, case_year, case_type)
            
            # Handle captcha if present
            if self._has_captcha():
                logger.info("Captcha detected, solving...")
                captcha_solved = self._solve_captcha()
                if not captcha_solved:
                    raise Exception("Failed to solve captcha")
            
            # Submit search
            search_results = self._submit_search()
            
            # Parse results
            parsed_data = self._parse_search_results(search_results)
            
            return {
                'success': True,
                'data': parsed_data,
                'raw_html': search_results
            }
            
        except Exception as e:
            logger.error(f"Error searching case: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            self.close_driver()
    
    def _fill_search_form(self, case_number: str, case_year: int, case_type: str) -> Dict:
        """Fill the case search form"""
        try:
            # Wait for form to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "form"))
            )
            
            # Find form elements (these selectors may need adjustment based on actual portal)
            case_number_input = self.driver.find_element(By.NAME, "case_number")
            case_year_input = self.driver.find_element(By.NAME, "case_year")
            case_type_select = self.driver.find_element(By.NAME, "case_type")
            
            # Fill form
            case_number_input.clear()
            case_number_input.send_keys(case_number)
            
            case_year_input.clear()
            case_year_input.send_keys(str(case_year))
            
            # Select case type
            from selenium.webdriver.support.ui import Select
            select = Select(case_type_select)
            select.select_by_visible_text(case_type)
            
            return {
                'case_number': case_number,
                'case_year': case_year,
                'case_type': case_type
            }
            
        except Exception as e:
            logger.error(f"Error filling form: {str(e)}")
            raise
    
    def _has_captcha(self) -> bool:
        """Check if captcha is present on the page"""
        captcha_selectors = [
            "img[src*='captcha']",
            "img[alt*='captcha']",
            ".captcha",
            "#captcha"
        ]
        
        for selector in captcha_selectors:
            try:
                if self.driver.find_element(By.CSS_SELECTOR, selector):
                    return True
            except:
                continue
        
        return False
    
    def _solve_captcha(self) -> bool:
        """Solve captcha (placeholder implementation)"""
        # In a real implementation, you would:
        # 1. Extract captcha image
        # 2. Use OCR or captcha solving service
        # 3. Enter the solved text
        # 4. Return success/failure
        
        logger.info("Captcha solving not implemented - manual intervention required")
        return True  # Placeholder
    
    def _submit_search(self) -> str:
        """Submit the search form and return results"""
        try:
            # Find and click submit button
            submit_button = self.driver.find_element(By.CSS_SELECTOR, "input[type='submit'], button[type='submit']")
            submit_button.click()
            
            # Wait for results
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".search-results, .case-details, .no-results"))
            )
            
            # Return page source
            return self.driver.page_source
            
        except Exception as e:
            logger.error(f"Error submitting search: {str(e)}")
            raise
    
    def _parse_search_results(self, html_content: str) -> Dict:
        """Parse search results from HTML"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Check if no results found
        no_results = soup.find(text=re.compile(r'no.*result|not.*found', re.I))
        if no_results:
            return {
                'found': False,
                'message': 'No case found matching the criteria'
            }
        
        # Parse case details (these selectors are placeholders)
        case_data = {
            'found': True,
            'case_number': self._extract_text(soup, '.case-number'),
            'case_title': self._extract_text(soup, '.case-title'),
            'filing_date': self._extract_text(soup, '.filing-date'),
            'next_hearing_date': self._extract_text(soup, '.next-hearing'),
            'case_status': self._extract_text(soup, '.case-status'),
            'petitioners': self._extract_list(soup, '.petitioners li'),
            'respondents': self._extract_list(soup, '.respondents li'),
            'case_history': self._extract_case_history(soup),
            'acts': self._extract_list(soup, '.acts li'),
            'orders': self._extract_orders(soup),
            'process_details': self._extract_process_details(soup)
        }
        
        return case_data
    
    def _extract_text(self, soup: BeautifulSoup, selector: str) -> str:
        """Extract text from element"""
        element = soup.select_one(selector)
        return element.get_text(strip=True) if element else ""
    
    def _extract_list(self, soup: BeautifulSoup, selector: str) -> List[str]:
        """Extract list of text from elements"""
        elements = soup.select(selector)
        return [elem.get_text(strip=True) for elem in elements]
    
    def _extract_case_history(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract case history"""
        history_items = soup.select('.case-history .history-item')
        history = []
        
        for item in history_items:
            date_elem = item.select_one('.date')
            event_elem = item.select_one('.event')
            
            if date_elem and event_elem:
                history.append({
                    'date': date_elem.get_text(strip=True),
                    'event': event_elem.get_text(strip=True)
                })
        
        return history
    
    def _extract_orders(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract orders and judgments"""
        order_items = soup.select('.orders .order-item')
        orders = []
        
        for item in order_items:
            date_elem = item.select_one('.date')
            type_elem = item.select_one('.type')
            file_elem = item.select_one('.file-link')
            
            if date_elem and type_elem:
                orders.append({
                    'date': date_elem.get_text(strip=True),
                    'type': type_elem.get_text(strip=True),
                    'file': file_elem.get('href') if file_elem else None
                })
        
        return orders
    
    def _extract_process_details(self, soup: BeautifulSoup) -> Dict:
        """Extract process details"""
        return {
            'court': self._extract_text(soup, '.court-name'),
            'judge': self._extract_text(soup, '.judge-name'),
            'case_type': self._extract_text(soup, '.case-type'),
            'stage': self._extract_text(soup, '.case-stage')
        }
    
    def download_order(self, order_url: str, filename: str = None) -> bytes:
        """Download order/judgment file"""
        try:
            response = self.session.get(order_url)
            response.raise_for_status()
            
            if not filename:
                filename = f"order_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            
            return response.content
            
        except Exception as e:
            logger.error(f"Error downloading order: {str(e)}")
            raise
    
    def get_cause_list(self, court_id: str, date: date = None) -> Dict:
        """Get cause list for a specific court and date"""
        if not date:
            date = date.today()
        
        try:
            # This would be implemented based on specific court portal
            # For now, return mock data
            return {
                'success': True,
                'date': date.isoformat(),
                'cases': [
                    {
                        'case_number': '12345/2023',
                        'parties': 'ABC vs XYZ',
                        'time': '10:00 AM',
                        'court_room': 'Court Room 1',
                        'judge': 'Hon. Justice ABC'
                    }
                ]
            }
            
        except Exception as e:
            logger.error(f"Error getting cause list: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
