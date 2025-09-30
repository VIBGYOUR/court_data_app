# Court Data Fetcher & Judgement Downloader

A comprehensive web application for searching and downloading case details, judgments, and orders from Indian courts, along with cause list functionality.

## Features

- **Case Search**: Search for cases by case number, type, and year across all Indian courts
- **Case Details**: View comprehensive case information including parties, history, and status
- **Document Download**: Download judgments, orders, and other case documents in PDF format
- **Cause Lists**: View daily cause lists for courts to see cases scheduled for hearing
- **Multi-Court Support**: Works with High Courts and District Courts across India
- **Captcha Handling**: Automated captcha solving for seamless searches
- **Responsive Design**: Modern, mobile-friendly interface

## Project Structure

```
court_data_app/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── models/               # Database models
│   └── __init__.py       # SQLAlchemy models
├── routes/               # Flask routes and views
│   └── __init__.py       # Route definitions
├── scrapers/             # Web scraping modules
│   ├── __init__.py
│   ├── court_scraper.py  # Main court portal scraper
│   └── captcha_solver.py # Captcha solving utilities
├── templates/            # HTML templates
│   ├── base.html         # Base template
│   ├── index.html        # Home page
│   ├── select_state.html # State selection
│   ├── select_district.html # District selection
│   ├── initialize_session.html # Session setup
│   ├── select_case_type.html # Case type selection
│   ├── enter_case_details.html # Case details form
│   ├── solve_captcha.html # Captcha solving
│   ├── search_results.html # Search results
│   └── case_details.html # Detailed case view
└── static/               # Static assets
    ├── css/
    │   └── style.css     # Custom styles
    ├── js/
    │   └── main.js       # JavaScript functionality
    └── images/           # Image assets
```

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd court_data_app
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install additional system dependencies**
   
   For OCR functionality (captcha solving):
   ```bash
   # Ubuntu/Debian
   sudo apt-get install tesseract-ocr
   
   # Windows
   # Download and install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
   
   # macOS
   brew install tesseract
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the application**
   Open your browser and navigate to `http://localhost:5000`

## Usage

### Searching for Cases

1. **Select State**: Choose the state where the court is located
2. **Select District**: Select the specific district
3. **Initialize Session**: Set up connection to the court portal
4. **Select Case Type**: Choose the type of case (Civil, Criminal, etc.)
5. **Enter Case Details**: Input case number and year
6. **Solve Captcha**: Complete the security verification
7. **View Results**: Review search results and access case details

### Viewing Case Details

The case details page provides comprehensive information including:
- **Case Information**: Number, title, filing date, next hearing, status
- **Parties**: Petitioners and respondents
- **Case History**: Timeline of case events
- **Acts & Sections**: Applicable legal provisions
- **Orders & Judgments**: Downloadable documents
- **Process Details**: Court, judge, case type, and current stage

### Cause Lists

Access daily cause lists to view:
- Cases scheduled for hearing
- Court room assignments
- Hearing times
- Assigned judges

## Supported Courts

### High Courts
- All 25 High Courts across India
- Supreme Court of India
- Specialized tribunals

### District Courts
- District and Sessions Courts
- Family Courts
- Commercial Courts
- Consumer Courts

## Technical Details

### Backend
- **Framework**: Flask (Python)
- **Database**: SQLite (easily configurable for PostgreSQL)
- **Web Scraping**: Selenium WebDriver + BeautifulSoup
- **OCR**: Tesseract for captcha solving
- **API**: RESTful endpoints for frontend communication

### Frontend
- **Framework**: Bootstrap 5
- **Icons**: Font Awesome
- **JavaScript**: Vanilla JS with modern ES6+ features
- **Responsive**: Mobile-first design approach

### Scraping Capabilities
- **Multi-Portal Support**: Handles different court portal structures
- **Captcha Solving**: Automated image and text captcha resolution
- **Session Management**: Maintains court portal sessions
- **Error Handling**: Robust error handling and retry mechanisms

## Configuration

### Environment Variables
Create a `.env` file in the project root:
```env
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///court_data.db
TESSERACT_CMD=/usr/bin/tesseract  # Path to tesseract executable
```

### Database Configuration
The application uses SQLite by default. To use PostgreSQL:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:password@localhost/court_data'
```

## API Endpoints

- `GET /` - Home page
- `GET /select_state` - State selection page
- `GET /select_district/<state>` - District selection
- `POST /initialize_session` - Initialize court session
- `GET /select_case_type` - Case type selection
- `GET /enter_case_details` - Case details form
- `GET /solve_captcha` - Captcha solving page
- `GET /search_results` - Search results
- `GET /case_details/<id>` - Detailed case view
- `POST /api/search_case` - API endpoint for case search
- `GET /api/courts` - Get available courts
- `GET /api/cause_list/<court_id>` - Get cause list
- `GET /api/download_order/<filename>` - Download order/judgment

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Legal Notice

This application is for educational and research purposes. Users are responsible for:
- Complying with court portal terms of service
- Respecting rate limits and usage policies
- Ensuring proper authorization for accessing case data
- Following applicable laws and regulations

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the code comments for implementation details

## Roadmap

- [ ] Enhanced captcha solving with machine learning
- [ ] Support for more court portals
- [ ] Bulk case search functionality
- [ ] Case tracking and notifications
- [ ] Advanced search filters
- [ ] API rate limiting and caching
- [ ] User authentication and case history
- [ ] Mobile application
