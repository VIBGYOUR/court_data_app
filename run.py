#!/usr/bin/env python3
"""
Simple startup script for Court Data Fetcher
"""

import os
import sys
from app import app, db

def create_sample_data():
    """Create sample data for testing"""
    from models import Court, CaseQuery
    from datetime import datetime, timedelta
    import json
    
    # Add sample courts if none exist
    if Court.query.count() == 0:
        sample_courts = [
            Court(
                name="Delhi High Court",
                state="Delhi",
                district="New Delhi",
                court_type="High Court",
                portal_url="https://delhihighcourt.nic.in/"
            ),
            Court(
                name="Bombay High Court",
                state="Maharashtra",
                district="Mumbai",
                court_type="High Court",
                portal_url="https://bombayhighcourt.nic.in/"
            ),
            Court(
                name="Karnataka High Court",
                state="Karnataka",
                district="Bangalore",
                court_type="High Court",
                portal_url="https://karnatakajudiciary.kar.nic.in/"
            ),
            Court(
                name="Himachal Pradesh High Court",
                state="Himachal Pradesh",
                district="Shimla",
                court_type="High Court",
                portal_url="https://hphighcourt.nic.in/"
            ),
            Court(
                name="Tamil Nadu High Court",
                state="Tamil Nadu",
                district="Chennai",
                court_type="High Court",
                portal_url="https://www.hcmadras.tn.nic.in/"
            ),
            Court(
                name="Gujarat High Court",
                state="Gujarat",
                district="Ahmedabad",
                court_type="High Court",
                portal_url="https://gujarathighcourt.nic.in/"
            )
        ]
        
        for court in sample_courts:
            db.session.add(court)
        
        db.session.commit()
        print("Sample courts added to database")
    
    # Add sample query logs if none exist
    if CaseQuery.query.count() == 0:
        courts = Court.query.all()
        sample_queries = [
            {
                'case_type': 'Civil',
                'case_number': '133',
                'case_year': 2023,
                'court_id': courts[3].id,  # Himachal Pradesh
                'status': 'success',
                'raw_response': json.dumps({'case_found': True, 'case_details': 'Sample case data'}),
                'parsed_data': json.dumps({'case_number': '133/2023', 'status': 'Active'})
            },
            {
                'case_type': 'Criminal',
                'case_number': '456',
                'case_year': 2023,
                'court_id': courts[3].id,  # Himachal Pradesh
                'status': 'success',
                'raw_response': json.dumps({'case_found': True, 'case_details': 'Criminal case data'}),
                'parsed_data': json.dumps({'case_number': '456/2023', 'status': 'Pending'})
            },
            {
                'case_type': 'Property',
                'case_number': '789',
                'case_year': 2023,
                'court_id': courts[3].id,  # Himachal Pradesh
                'status': 'success',
                'raw_response': json.dumps({'case_found': True, 'case_details': 'Property case data'}),
                'parsed_data': json.dumps({'case_number': '789/2023', 'status': 'Active'})
            },
            {
                'case_type': 'Commercial',
                'case_number': '101',
                'case_year': 2023,
                'court_id': courts[4].id,  # Tamil Nadu
                'status': 'success',
                'raw_response': json.dumps({'case_found': True, 'case_details': 'Commercial case data'}),
                'parsed_data': json.dumps({'case_number': '101/2023', 'status': 'Active'})
            },
            {
                'case_type': 'Family',
                'case_number': '202',
                'case_year': 2023,
                'court_id': courts[5].id,  # Gujarat
                'status': 'success',
                'raw_response': json.dumps({'case_found': True, 'case_details': 'Family case data'}),
                'parsed_data': json.dumps({'case_number': '202/2023', 'status': 'Pending'})
            }
        ]
        
        for i, query_data in enumerate(sample_queries):
            query = CaseQuery(
                case_type=query_data['case_type'],
                case_number=query_data['case_number'],
                case_year=query_data['case_year'],
                court_id=query_data['court_id'],
                status=query_data['status'],
                raw_response=query_data['raw_response'],
                parsed_data=query_data['parsed_data'],
                query_timestamp=datetime.now() - timedelta(days=i*2, hours=i*3)
            )
            db.session.add(query)
        
        db.session.commit()
        print("Sample query logs added to database")

def main():
    """Main function to run the application"""
    print("Starting Court Data Fetcher...")
    print("=" * 50)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        print("Database tables created/verified")
        
        # Add sample data
        create_sample_data()
    
    print("\nApplication is ready!")
    print("Access the application at: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Run the application
    try:
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\nShutting down...")
        sys.exit(0)

if __name__ == '__main__':
    main()