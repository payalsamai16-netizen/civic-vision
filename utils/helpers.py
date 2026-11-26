import re
from datetime import date
def validate_complaint(title,description,ward,location,severity,safety,complaint_date):
 if not title.strip():return 'Complaint title is required.'
 if len(title)>120:return 'Title must be 120 characters or fewer.'
 if len(description.strip())<10:return 'Description must contain at least 10 characters.'
 if len(description)>5000:return 'Description must be 5000 characters or fewer.'
 if not ward.strip() or not location.strip():return 'Ward and location are required.'
 if not 1<=int(severity)<=5 or not 1<=int(safety)<=5:return 'Severity and safety risk must be between 1 and 5.'
 if complaint_date>date.today():return 'Complaint date cannot be in the future.'
 return None
def safe_filename(name):return re.sub(r'[^A-Za-z0-9._-]','_',name)[:100]
