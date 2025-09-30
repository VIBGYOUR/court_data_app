from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

# Create a separate db instance for models
db = SQLAlchemy()

class Court(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    state = db.Column(db.String(100), nullable=False)
    district = db.Column(db.String(100), nullable=False)
    court_type = db.Column(db.String(50), nullable=False)  # High Court, District Court
    portal_url = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class CaseQuery(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    case_type = db.Column(db.String(100), nullable=False)
    case_number = db.Column(db.String(100), nullable=False)
    case_year = db.Column(db.Integer, nullable=False)
    court_id = db.Column(db.Integer, db.ForeignKey('court.id'), nullable=False)
    query_timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    raw_response = db.Column(db.Text)
    parsed_data = db.Column(db.Text)  # JSON string
    status = db.Column(db.String(50), default='pending')  # pending, success, failed

class CaseDetail(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    case_query_id = db.Column(db.Integer, db.ForeignKey('case_query.id'), nullable=False)
    case_number = db.Column(db.String(100), nullable=False)
    case_title = db.Column(db.String(500))
    filing_date = db.Column(db.Date)
    next_hearing_date = db.Column(db.Date)
    case_status = db.Column(db.String(200))
    petitioners = db.Column(db.Text)  # JSON string
    respondents = db.Column(db.Text)  # JSON string
    case_history = db.Column(db.Text)  # JSON string
    acts = db.Column(db.Text)  # JSON string
    orders = db.Column(db.Text)  # JSON string
    process_details = db.Column(db.Text)  # JSON string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class CauseList(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    court_id = db.Column(db.Integer, db.ForeignKey('court.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    cases = db.Column(db.Text)  # JSON string of cases
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
