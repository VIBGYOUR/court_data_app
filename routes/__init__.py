from flask import Blueprint, render_template, request, jsonify, send_file, redirect, url_for
from models import db, Court, CaseQuery, CaseDetail, CauseList
import json
from datetime import datetime, date
import os

main = Blueprint('main', __name__)

# Indian states and districts data
INDIAN_STATES = {
    "Andhra Pradesh": ["Anantapur", "Chittoor", "East Godavari", "Guntur", "Krishna", "Kurnool", "Nellore", "Prakasam", "Srikakulam", "Visakhapatnam", "Vizianagaram", "West Godavari", "YSR Kadapa"],
    "Arunachal Pradesh": ["Anjaw", "Changlang", "Dibang Valley", "East Kameng", "East Siang", "Kamle", "Kra Daadi", "Kurung Kumey", "Lepa Rada", "Lohit", "Longding", "Lower Dibang Valley", "Lower Siang", "Lower Subansiri", "Namsai", "Pakke Kessang", "Papum Pare", "Shi Yomi", "Siang", "Tawang", "Tirap", "Upper Siang", "Upper Subansiri", "West Kameng", "West Siang"],
    "Assam": ["Baksa", "Barpeta", "Biswanath", "Bongaigaon", "Cachar", "Charaideo", "Chirang", "Darrang", "Dhemaji", "Dhubri", "Dibrugarh", "Dima Hasao", "Goalpara", "Golaghat", "Hailakandi", "Hojai", "Jorhat", "Kamrup", "Kamrup Metropolitan", "Karbi Anglong", "Karimganj", "Kokrajhar", "Lakhimpur", "Majuli", "Morigaon", "Nagaon", "Nalbari", "Sivasagar", "Sonitpur", "South Salmara-Mankachar", "Tinsukia", "Udalguri", "West Karbi Anglong"],
    "Bihar": ["Araria", "Arwal", "Aurangabad", "Banka", "Begusarai", "Bhagalpur", "Bhojpur", "Buxar", "Darbhanga", "East Champaran", "Gaya", "Gopalganj", "Jamui", "Jehanabad", "Kaimur", "Katihar", "Khagaria", "Kishanganj", "Lakhisarai", "Madhepura", "Madhubani", "Munger", "Muzaffarpur", "Nalanda", "Nawada", "Patna", "Purnia", "Rohtas", "Saharsa", "Samastipur", "Saran", "Sheikhpura", "Sheohar", "Sitamarhi", "Siwan", "Supaul", "Vaishali", "West Champaran"],
    "Chhattisgarh": ["Balod", "Baloda Bazar", "Balrampur", "Bastar", "Bemetara", "Bijapur", "Bilaspur", "Dantewada", "Dhamtari", "Durg", "Gariaband", "Janjgir-Champa", "Jashpur", "Kabirdham", "Kanker", "Kondagaon", "Korba", "Koriya", "Mahasamund", "Mungeli", "Narayanpur", "Raigarh", "Raipur", "Rajnandgaon", "Sukma", "Surajpur", "Surguja"],
    "Goa": ["North Goa", "South Goa"],
    "Gujarat": ["Ahmedabad", "Amreli", "Anand", "Aravalli", "Banaskantha", "Bharuch", "Bhavnagar", "Botad", "Chhota Udaipur", "Dahod", "Dang", "Devbhoomi Dwarka", "Gandhinagar", "Gir Somnath", "Jamnagar", "Junagadh", "Kheda", "Kutch", "Mahisagar", "Mehsana", "Morbi", "Narmada", "Navsari", "Panchmahal", "Patan", "Porbandar", "Rajkot", "Sabarkantha", "Surat", "Surendranagar", "Tapi", "Vadodara", "Valsad"],
    "Haryana": ["Ambala", "Bhiwani", "Charkhi Dadri", "Faridabad", "Fatehabad", "Gurugram", "Hisar", "Jhajjar", "Jind", "Kaithal", "Karnal", "Kurukshetra", "Mahendragarh", "Nuh", "Palwal", "Panchkula", "Panipat", "Rewari", "Rohtak", "Sirsa", "Sonipat", "Yamunanagar"],
    "Himachal Pradesh": ["Bilaspur", "Chamba", "Hamirpur", "Kangra", "Kinnaur", "Kullu", "Lahaul and Spiti", "Mandi", "Shimla", "Sirmaur", "Solan", "Una"],
    "Jharkhand": ["Bokaro", "Chatra", "Deoghar", "Dhanbad", "Dumka", "East Singhbhum", "Garhwa", "Giridih", "Godda", "Gumla", "Hazaribagh", "Jamtara", "Khunti", "Koderma", "Latehar", "Lohardaga", "Pakur", "Palamu", "Ramgarh", "Ranchi", "Sahibganj", "Seraikela Kharsawan", "Simdega", "West Singhbhum"],
    "Karnataka": ["Bagalkot", "Ballari", "Belagavi", "Bengaluru Rural", "Bengaluru Urban", "Bidar", "Chamarajanagar", "Chikballapur", "Chikkamagaluru", "Chitradurga", "Dakshina Kannada", "Davangere", "Dharwad", "Gadag", "Hassan", "Haveri", "Kalaburagi", "Kodagu", "Kolar", "Koppal", "Mandya", "Mysuru", "Raichur", "Ramanagara", "Shivamogga", "Tumakuru", "Udupi", "Uttara Kannada", "Vijayapura", "Yadgir"],
    "Kerala": ["Alappuzha", "Ernakulam", "Idukki", "Kannur", "Kasaragod", "Kollam", "Kottayam", "Kozhikode", "Malappuram", "Palakkad", "Pathanamthitta", "Thiruvananthapuram", "Thrissur", "Wayanad"],
    "Madhya Pradesh": ["Agar Malwa", "Alirajpur", "Anuppur", "Ashoknagar", "Balaghat", "Barwani", "Betul", "Bhind", "Bhopal", "Burhanpur", "Chhatarpur", "Chhindwara", "Damoh", "Datia", "Dewas", "Dhar", "Dindori", "Guna", "Gwalior", "Harda", "Hoshangabad", "Indore", "Jabalpur", "Jhabua", "Katni", "Khandwa", "Khargone", "Mandla", "Mandsaur", "Morena", "Narsinghpur", "Neemuch", "Panna", "Raisen", "Rajgarh", "Ratlam", "Rewa", "Sagar", "Satna", "Sehore", "Seoni", "Shahdol", "Shajapur", "Sheopur", "Shivpuri", "Sidhi", "Singrauli", "Tikamgarh", "Ujjain", "Umaria", "Vidisha"],
    "Maharashtra": ["Ahmednagar", "Akola", "Amravati", "Aurangabad", "Beed", "Bhandara", "Buldhana", "Chandrapur", "Dhule", "Gadchiroli", "Gondia", "Hingoli", "Jalgaon", "Jalna", "Kolhapur", "Latur", "Mumbai City", "Mumbai Suburban", "Nagpur", "Nanded", "Nandurbar", "Nashik", "Osmanabad", "Palghar", "Parbhani", "Pune", "Raigad", "Ratnagiri", "Sangli", "Satara", "Sindhudurg", "Solapur", "Thane", "Wardha", "Washim", "Yavatmal"],
    "Manipur": ["Bishnupur", "Chandel", "Churachandpur", "Imphal East", "Imphal West", "Jiribam", "Kakching", "Kamjong", "Kangpokpi", "Noney", "Pherzawl", "Senapati", "Tamenglong", "Tengnoupal", "Thoubal", "Ukhrul"],
    "Meghalaya": ["East Garo Hills", "East Jaintia Hills", "East Khasi Hills", "North Garo Hills", "Ri Bhoi", "South Garo Hills", "South West Garo Hills", "South West Khasi Hills", "West Garo Hills", "West Jaintia Hills", "West Khasi Hills"],
    "Mizoram": ["Aizawl", "Champhai", "Hnahthial", "Khawzawl", "Kolasib", "Lawngtlai", "Lunglei", "Mamit", "Saiha", "Saitual", "Serchhip"],
    "Nagaland": ["Dimapur", "Kiphire", "Kohima", "Longleng", "Mokokchung", "Mon", "Peren", "Phek", "Tuensang", "Wokha", "Zunheboto"],
    "Odisha": ["Angul", "Balangir", "Balasore", "Bargarh", "Bhadrak", "Boudh", "Cuttack", "Deogarh", "Dhenkanal", "Gajapati", "Ganjam", "Jagatsinghpur", "Jajpur", "Jharsuguda", "Kalahandi", "Kandhamal", "Kendrapara", "Kendujhar", "Khordha", "Koraput", "Malkangiri", "Mayurbhanj", "Nabarangpur", "Nayagarh", "Nuapada", "Puri", "Rayagada", "Sambalpur", "Subarnapur", "Sundargarh"],
    "Punjab": ["Amritsar", "Barnala", "Bathinda", "Faridkot", "Fatehgarh Sahib", "Fazilka", "Ferozepur", "Gurdaspur", "Hoshiarpur", "Jalandhar", "Kapurthala", "Ludhiana", "Mansa", "Moga", "Muktsar", "Pathankot", "Patiala", "Rupnagar", "Sahibzada Ajit Singh Nagar", "Sangrur", "Shahid Bhagat Singh Nagar", "Tarn Taran"],
    "Rajasthan": ["Ajmer", "Alwar", "Banswara", "Baran", "Barmer", "Bharatpur", "Bhilwara", "Bikaner", "Bundi", "Chittorgarh", "Churu", "Dausa", "Dholpur", "Dungarpur", "Hanumangarh", "Jaipur", "Jaisalmer", "Jalore", "Jhalawar", "Jhunjhunu", "Jodhpur", "Karauli", "Kota", "Nagaur", "Pali", "Pratapgarh", "Rajsamand", "Sawai Madhopur", "Sikar", "Sirohi", "Sri Ganganagar", "Tonk", "Udaipur"],
    "Sikkim": ["East Sikkim", "North Sikkim", "South Sikkim", "West Sikkim"],
    "Tamil Nadu": ["Ariyalur", "Chengalpattu", "Chennai", "Coimbatore", "Cuddalore", "Dharmapuri", "Dindigul", "Erode", "Kallakurichi", "Kancheepuram", "Karur", "Krishnagiri", "Madurai", "Mayiladuthurai", "Nagapattinam", "Namakkal", "Nilgiris", "Perambalur", "Pudukkottai", "Ramanathapuram", "Ranipet", "Salem", "Sivaganga", "Tenkasi", "Thanjavur", "Theni", "Thoothukudi", "Tiruchirappalli", "Tirunelveli", "Tirupathur", "Tiruppur", "Tiruvallur", "Tiruvannamalai", "Tiruvarur", "Vellore", "Viluppuram", "Virudhunagar"],
    "Telangana": ["Adilabad", "Bhadradri Kothagudem", "Hyderabad", "Jagtial", "Jangaon", "Jayashankar Bhupalpally", "Jogulamba Gadwal", "Kamareddy", "Karimnagar", "Khammam", "Komaram Bheem Asifabad", "Mahabubabad", "Mahabubnagar", "Mancherial", "Medak", "Medchal-Malkajgiri", "Mulugu", "Nagarkurnool", "Nalgonda", "Narayanpet", "Nirmal", "Nizamabad", "Peddapalli", "Rajanna Sircilla", "Rangareddy", "Sangareddy", "Siddipet", "Suryapet", "Vikarabad", "Wanaparthy", "Warangal Rural", "Warangal Urban", "Yadadri Bhuvanagiri"],
    "Tripura": ["Dhalai", "Gomati", "Khowai", "North Tripura", "Sepahijala", "South Tripura", "Unakoti", "West Tripura"],
    "Uttar Pradesh": ["Agra", "Aligarh", "Allahabad", "Ambedkar Nagar", "Amethi", "Amroha", "Auraiya", "Ayodhya", "Azamgarh", "Baghpat", "Bahraich", "Ballia", "Balrampur", "Banda", "Barabanki", "Bareilly", "Basti", "Bhadohi", "Bijnor", "Budaun", "Bulandshahr", "Chandauli", "Chitrakoot", "Deoria", "Etah", "Etawah", "Farrukhabad", "Fatehpur", "Firozabad", "Gautam Buddha Nagar", "Ghaziabad", "Ghazipur", "Gonda", "Gorakhpur", "Hamirpur", "Hapur", "Hardoi", "Hathras", "Jalaun", "Jaunpur", "Jhansi", "Kannauj", "Kanpur Dehat", "Kanpur Nagar", "Kasganj", "Kaushambi", "Kheri", "Kushinagar", "Lalitpur", "Lucknow", "Maharajganj", "Mahoba", "Mainpuri", "Mathura", "Mau", "Meerut", "Mirzapur", "Moradabad", "Muzaffarnagar", "Pilibhit", "Pratapgarh", "Prayagraj", "Raebareli", "Rampur", "Saharanpur", "Sambhal", "Sant Kabir Nagar", "Shahjahanpur", "Shamli", "Shravasti", "Siddharthnagar", "Sitapur", "Sonbhadra", "Sultanpur", "Unnao", "Varanasi"],
    "Uttarakhand": ["Almora", "Bageshwar", "Chamoli", "Champawat", "Dehradun", "Haridwar", "Nainital", "Pauri Garhwal", "Pithoragarh", "Rudraprayag", "Tehri Garhwal", "Udham Singh Nagar", "Uttarkashi"],
    "West Bengal": ["Alipurduar", "Bankura", "Birbhum", "Cooch Behar", "Dakshin Dinajpur", "Darjeeling", "Hooghly", "Howrah", "Jalpaiguri", "Jhargram", "Kalimpong", "Kolkata", "Malda", "Murshidabad", "Nadia", "North 24 Parganas", "Paschim Bardhaman", "Paschim Medinipur", "Purba Bardhaman", "Purba Medinipur", "Purulia", "South 24 Parganas", "Uttar Dinajpur"]
}

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/select_state')
def select_state():
    return render_template('select_state.html', states=list(INDIAN_STATES.keys()))

@main.route('/select_district/<state>')
def select_district(state):
    districts = INDIAN_STATES.get(state, [])
    return render_template('select_district.html', state=state, districts=districts)

@main.route('/initialize_session', methods=['GET', 'POST'])
def initialize_session():
    if request.method == 'POST':
        data = request.get_json()
        state = data.get('state')
        district = data.get('district')
        
        # Store session data (in a real app, you'd use sessions)
        return jsonify({
            'success': True,
            'message': f'Session initialized for {district}, {state}',
            'redirect': '/select_case_type'
        })
    
    # Handle GET request with state and district parameters
    state = request.args.get('state')
    district = request.args.get('district')
    
    if state and district:
        # Show the initialize session page with the selected state and district
        return render_template('initialize_session.html', state=state, district=district)
    
    return render_template('initialize_session.html', state=state, district=district)

@main.route('/select_court')
def select_court():
    state = request.args.get('state')
    district = request.args.get('district')
    
    # Get courts for the selected state and district
    # In a real app, you'd query the database for courts in that location
    courts = Court.query.filter_by(state=state, district=district).all()
    
    # If no courts found, create some sample courts for demonstration
    if not courts:
        sample_courts = [
            Court(
                name=f"{district} District Court",
                state=state,
                district=district,
                court_type="District Court",
                portal_url=f"https://{district.lower().replace(' ', '')}.ecourts.gov.in"
            ),
            Court(
                name=f"{district} Sessions Court",
                state=state,
                district=district,
                court_type="Sessions Court",
                portal_url=f"https://{district.lower().replace(' ', '')}.ecourts.gov.in"
            ),
            Court(
                name=f"{district} Family Court",
                state=state,
                district=district,
                court_type="Family Court",
                portal_url=f"https://{district.lower().replace(' ', '')}.ecourts.gov.in"
            )
        ]
        
        for court in sample_courts:
            db.session.add(court)
        db.session.commit()
        courts = sample_courts
    
    return render_template('select_court.html', state=state, district=district, courts=courts)

@main.route('/select_case_type')
def select_case_type():
    state = request.args.get('state')
    district = request.args.get('district')
    court = request.args.get('court')
    
    case_types = [
        "Civil", "Criminal", "Family", "Commercial", "Tax", "Labour", 
        "Constitutional", "Service", "Property", "Contract", "Tort", "Other"
    ]
    return render_template('select_case_type.html', case_types=case_types, state=state, district=district, court=court)

@main.route('/enter_case_details')
def enter_case_details():
    return render_template('enter_case_details.html')

@main.route('/solve_captcha')
def solve_captcha():
    return render_template('solve_captcha.html')

@main.route('/search_results')
def search_results():
    return render_template('search_results.html')

@main.route('/case_details/<int:case_id>')
def case_details(case_id):
    # In a real app, you'd fetch this from database
    sample_case = {
        'id': case_id,
        'case_number': '12345/2023',
        'case_title': 'Sample vs Sample Case',
        'filing_date': '2023-01-15',
        'next_hearing_date': '2024-01-15',
        'case_status': 'Pending',
        'petitioners': ['John Doe', 'Jane Smith'],
        'respondents': ['ABC Corporation', 'XYZ Ltd'],
        'case_history': [
            {'date': '2023-01-15', 'event': 'Case filed'},
            {'date': '2023-02-15', 'event': 'First hearing'},
            {'date': '2023-03-15', 'event': 'Evidence submitted'}
        ],
        'acts': ['Indian Penal Code 1860', 'Code of Criminal Procedure 1973'],
        'orders': [
            {'date': '2023-02-15', 'type': 'Interim Order', 'file': 'order1.pdf'},
            {'date': '2023-03-15', 'type': 'Evidence Order', 'file': 'order2.pdf'}
        ],
        'process_details': {
            'court': 'Delhi High Court',
            'judge': 'Hon. Justice ABC',
            'case_type': 'Civil',
            'stage': 'Evidence'
        }
    }
    return render_template('case_details.html', case=sample_case)

@main.route('/api/courts')
def get_courts():
    courts = Court.query.all()
    return jsonify([{
        'id': court.id,
        'name': court.name,
        'state': court.state,
        'district': court.district,
        'court_type': court.court_type
    } for court in courts])

@main.route('/api/search_case', methods=['POST'])
def search_case():
    data = request.get_json()
    case_type = data.get('case_type')
    case_number = data.get('case_number')
    case_year = data.get('case_year')
    
    # Here you would implement the actual scraping logic
    # For now, return a mock response
    return jsonify({
        'success': True,
        'case_id': 1,
        'message': 'Case found successfully'
    })

@main.route('/api/download_order/<filename>')
def download_order(filename):
    import os
    from flask import abort
    
    # Check if file exists
    file_path = os.path.join('static', 'orders', filename)
    if not os.path.exists(file_path):
        abort(404, description="Order file not found")
    
    # Serve the file for viewing in browser (not as attachment)
    return send_file(file_path, mimetype='application/pdf')

@main.route('/api/cause_list/<int:court_id>')
def get_cause_list(court_id):
    # Mock cause list data
    cause_list = {
        'date': date.today().isoformat(),
        'cases': [
            {'case_number': '12345/2023', 'parties': 'ABC vs XYZ', 'time': '10:00 AM'},
            {'case_number': '12346/2023', 'parties': 'DEF vs GHI', 'time': '11:00 AM'},
            {'case_number': '12347/2023', 'parties': 'JKL vs MNO', 'time': '12:00 PM'}
        ]
    }
    return jsonify(cause_list)

@main.route('/query_logs')
def query_logs():
    """Statistics dashboard page"""
    # Get real statistics from the database
    total_queries = CaseQuery.query.count()
    successful_queries = CaseQuery.query.filter_by(status='success').count()
    failed_queries = CaseQuery.query.filter_by(status='failed').count()
    success_rate = (successful_queries / total_queries * 100) if total_queries > 0 else 0
    
    # Get most searched states
    from sqlalchemy import func
    most_searched_states = db.session.query(
        Court.state,
        func.count(CaseQuery.id).label('count')
    ).join(CaseQuery, Court.id == CaseQuery.court_id)\
     .group_by(Court.state)\
     .order_by(func.count(CaseQuery.id).desc())\
     .limit(10).all()
    
    # Get recent query logs
    recent_logs = CaseQuery.query.join(Court, CaseQuery.court_id == Court.id)\
                                .order_by(CaseQuery.query_timestamp.desc())\
                                .limit(20).all()
    
    # Format the data
    stats = {
        'total_queries': total_queries,
        'successful_queries': successful_queries,
        'failed_queries': failed_queries,
        'success_rate': success_rate,
        'most_searched_states': [
            {'name': state, 'count': count} for state, count in most_searched_states
        ],
        'recent_logs': [
            {
                'id': log.id,
                'timestamp': log.query_timestamp,
                'state': log.court.state,
                'district': log.court.district,
                'case_number': log.case_number,
                'status': log.status,
                'error': log.raw_response if log.status == 'failed' else None
            } for log in recent_logs
        ]
    }
    
    return render_template('query_logs.html', stats=stats)

@main.route('/api/query_log/<int:log_id>/json')
def get_query_log_json(log_id):
    """Get JSON data for a specific query log"""
    log = CaseQuery.query.get_or_404(log_id)
    
    # Parse the raw response if it exists
    try:
        raw_data = json.loads(log.raw_response) if log.raw_response else {}
    except:
        raw_data = {'error': 'Invalid JSON data'}
    
    # Parse the parsed data if it exists
    try:
        parsed_data = json.loads(log.parsed_data) if log.parsed_data else {}
    except:
        parsed_data = {'error': 'Invalid JSON data'}
    
    response_data = {
        'query_info': {
            'id': log.id,
            'case_type': log.case_type,
            'case_number': log.case_number,
            'case_year': log.case_year,
            'query_timestamp': log.query_timestamp.isoformat(),
            'status': log.status
        },
        'court_info': {
            'name': log.court.name,
            'state': log.court.state,
            'district': log.court.district,
            'court_type': log.court.court_type
        },
        'raw_response': raw_data,
        'parsed_data': parsed_data
    }
    
    return jsonify(response_data)
