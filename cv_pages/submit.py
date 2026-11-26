import streamlit as st,secrets
from datetime import date,datetime
from config import CATEGORIES,DEPARTMENTS,UPLOAD_DIR,WARDS
from database.db import rows,execute
from models.classifier import classify
from services.priority import score_priority
from utils.helpers import validate_complaint,safe_filename
def render_submit(user):
 st.title('Report an issue in Indore')
 st.caption('Submit a civic complaint for review in this Indore Municipal Corporation demonstration portal. Select the ward and add a recognizable local landmark.')
 with st.form('submit_complaint',clear_on_submit=True):
  title=st.text_input('Complaint title',max_chars=120);description=st.text_area('Detailed description',height=130,max_chars=5000)
  a,b=st.columns(2);category=a.selectbox('Reference category (AI predicts independently)',CATEGORIES);ward=b.selectbox('IMC ward',WARDS);location=st.text_input('Specific location / landmark',placeholder='e.g., near Rajwada, AB Road, Vijay Nagar')
  a,b,c=st.columns(3);d=a.date_input('Date noticed',value=date.today(),max_value=date.today());severity=b.slider('Severity',1,5,3);risk=c.slider('Public safety risk',1,5,2)
  image=st.file_uploader('Optional image (PNG/JPG/WEBP, max 5 MB)',type=['png','jpg','jpeg','webp']);go=st.form_submit_button('Submit complaint',type='primary')
 if not go:return
 err=validate_complaint(title,description,ward,location,severity,risk,d)
 if err:st.error(err);return
 if image and image.size>5*1024*1024:st.error('Image exceeds 5 MB.');return
 predicted,conf=classify(title+'. '+description);similar=rows('SELECT COUNT(*) AS n FROM complaints WHERE category=? AND ward=? AND complaint_date>=?',(predicted,ward,date.today().replace(day=1).isoformat()))[0]['n'];score,priority,reason,_=score_priority(severity,risk,similar,(date.today()-d).days,predicted)
 deps={x['name']:x['id'] for x in rows('SELECT id,name FROM departments')};dm={'Roads':'Public Works Department','Garbage':'Solid Waste Management','Drainage':'Water Works & Drainage','Water Supply':'Water Works & Drainage','Streetlights':'Electrical & Mechanical','Sanitation':'Health & Sanitation','Public Infrastructure':'Building & Infrastructure'};path=None
 if image:
  UPLOAD_DIR.mkdir(parents=True,exist_ok=True);path=str(UPLOAD_DIR/(datetime.now().strftime('%Y%m%d%H%M%S%f')+'_'+safe_filename(image.name)))
  with open(path,'wb') as f:f.write(image.getbuffer())
 code='CV-'+datetime.now().strftime('%y%m%d')+'-'+secrets.token_hex(3).upper();now=datetime.now().isoformat(timespec='seconds')
 cid=execute('INSERT INTO complaints(complaint_code,user_id,title,description,category,predicted_category,confidence,ward,location,complaint_date,severity,safety_risk,status,priority,priority_score,priority_reason,department_id,image_path,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(code,user['id'],title.strip(),description.strip(),predicted,predicted,conf,ward,location.strip(),d.isoformat(),severity,risk,'Submitted',priority,score,reason,deps[dm[predicted]],path,now,now))
 execute('INSERT INTO complaint_history(complaint_id,old_status,new_status,note,changed_by,changed_at) VALUES(?,?,?,?,?,?)',(cid,None,'Submitted','Complaint registered',user['id'],now))
 st.success(f'Complaint submitted. Your complaint ID is **{code}**.');st.info(f'AI category: **{predicted}** ({conf:.0%} model confidence). Priority: **{priority}** ({score}/100). Staff should review urgent safety concerns.')
