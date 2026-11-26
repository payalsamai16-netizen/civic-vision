from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / 'data'
DB_PATH = DATA_DIR / 'civic_vision.db'
UPLOAD_DIR = DATA_DIR / 'uploads'
SAMPLE_CSV = DATA_DIR / 'synthetic_complaints.csv'

CITY_NAME = 'Indore'
ORGANISATION_NAME = 'Indore Municipal Corporation (IMC)'
STATE_NAME = 'Madhya Pradesh'

# Ward labels based on publicly listed Indore Municipal Corporation ward names.
# Verify current ward/zone assignments with IMC before operational use.
WARD_NAMES = [
    'Sirpur', 'Chandan Nagar', 'Kalani Nagar', 'Sukhdev Nagar', 'Rajnagar',
    'Malharganj', 'Janta Colony', 'Juna Risala', 'Vrindavan', 'Banganga',
    'Bhagirathpura', 'Govind Colony', 'Sangam Nagar', 'Ashok Nagar', 'Bijasan',
    'Nandbag', 'Kushvah Nagar', 'Sant Kabir', 'Vishvakarma', 'Gauri Nagar',
    'Shyam Nagar', 'Pandit Dindayal Upadhyay', 'Swargiya Rajesh Joshi',
    'Sant Balaji Ath Maharaj', 'Nanda Nagar', 'Jeen Mata', 'Pashupati Nath',
    'Ma Tulja Bhavani', 'Dr. Shyam Prasad Mukharji', 'Sant Ravidas',
    'Maharaja Chatrasal', 'Atal Bihari Vajpeyi', 'Sukhliya', 'Shaheed Bhagat Singh',
    'Lasudiya Mori', 'Nipaniya', 'Sai Krupa', 'Haji Colony', 'Nahar Shahvali',
    'Khajrana Ganesh', 'Kailashpuri', 'Swami Vivekanand', 'Shrinagar', 'H.I.G.',
    'Dr. Bhimrao Ambedkar', 'Somnath', 'Sardar Vallabhbhai', 'Gita Bhavan',
    'Tilaknagar', 'Brajeshwari', 'Bhagvati Nagar', 'Musakhedi',
    'Dr. Maulana Azad Nagar', 'Residency', 'South Tukoganj', 'Snehalata Ganj',
    'Devi Ahilyabai', 'Imli Bazar', 'Harsiddhi', 'Ranipura', 'Tatya Sarvate',
    'Ravji Bazar', 'Navlakha', 'Chitavad', 'Sant Kanwarram', 'Shaheed Hemu Colony',
    'Maharaja Holkar', 'Bambai Bazar', 'Jawahar Marg', 'Loknayak Nagar',
    'Dravid Nagar', 'Lokmanya Nagar', 'Laxmansingh Chauhan', 'Vishnapuri',
    'Palda', 'Mundala Nayata', 'Bilawali', 'Choithram', 'Sukh Nivas',
    'Dr. Rajendra Prasad', 'Annapurna', 'Sudama Nagar', 'Gushmata Nagar',
    'Dwarkapuri', 'Prajapat Nagar'
]
WARDS = [f'Ward {i:02d} - {name}' for i, name in enumerate(WARD_NAMES, start=1)]

CATEGORIES = ['Roads', 'Garbage', 'Drainage', 'Water Supply', 'Streetlights', 'Sanitation', 'Public Infrastructure']
STATUSES = ['Submitted', 'Under Review', 'In Progress', 'Resolved']
PRIORITIES = ['Critical', 'High', 'Medium', 'Low']
DEPARTMENTS = [
    'Public Works Department',
    'Solid Waste Management',
    'Water Works & Drainage',
    'Electrical & Mechanical',
    'Health & Sanitation',
    'Building & Infrastructure',
    'IMC General Administration',
]
