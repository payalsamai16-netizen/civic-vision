from datetime import date,timedelta
from utils.helpers import validate_complaint,safe_filename
def test_valid():assert validate_complaint('Broken road','Road has a large dangerous pothole','Ward 01','Market Road',4,4,date.today()) is None
def test_short_description():assert validate_complaint('Issue','bad','Ward 01','Road',2,2,date.today()) is not None
def test_future_date():assert validate_complaint('Issue','Description long enough','Ward 01','Road',2,2,date.today()+timedelta(days=1)) is not None
def test_filename():assert '/' not in safe_filename('../../bad name.png')
