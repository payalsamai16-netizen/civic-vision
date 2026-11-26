import streamlit as st
from database.db import init_db,seed_if_empty
from services.auth import authenticate,create_user
from cv_pages.dashboard import render_dashboard
from cv_pages.submit import render_submit
from cv_pages.complaints import render_complaints
from cv_pages.emerging import render_emerging
from cv_pages.model_evaluation import render_model_evaluation
from cv_pages.reports import render_reports
from cv_pages.admin import render_admin
from cv_pages.ward_map import render_ward_map
st.set_page_config(page_title='CIVIC VISION | Indore',page_icon='🏙️',layout='wide')
init_db();seed_if_empty()
st.markdown('''<style>.block-container{padding-top:1.4rem}.cv-header{padding:22px 25px;border-radius:15px;background:linear-gradient(110deg,#263a8b,#5865d8);color:white;margin-bottom:18px}.cv-header h1{margin:0;color:white}.cv-header p{margin:.4rem 0 0;color:#eef1ff}[data-testid="stMetric"]{background:#f7faff;border:1px solid #e2eaf5;padding:14px;border-radius:12px}</style>''',unsafe_allow_html=True)
if 'user' not in st.session_state:st.session_state.user=None
def login():
 _,mid,_=st.columns([1,1.3,1])
 with mid:
  st.markdown('<div class="cv-header"><h1>🏙️ CIVIC VISION — INDORE</h1><p>Indore civic complaint intelligence · Ward-level prioritization and emerging issue detection</p></div>',unsafe_allow_html=True)
  t1,t2=st.tabs(['Sign in','Create account'])
  with t1:
   with st.form('login'):
    u=st.text_input('Username');p=st.text_input('Password',type='password');go=st.form_submit_button('Sign in',type='primary',use_container_width=True)
   if go:
    usr=authenticate(u.strip(),p)
    if usr:st.session_state.user=usr;st.rerun()
    else:st.error('Invalid username or password.')
   st.caption('Demo administrator: admin / Admin@123 — change before deployment.')
  with t2:
   with st.form('register'):
    name=st.text_input('Full name');u=st.text_input('Choose username');p=st.text_input('Password (8+ characters)',type='password');go=st.form_submit_button('Create ordinary-user account')
   if go:
    ok,msg=create_user(name.strip(),u.strip(),p)
    if ok:st.success('Account created. Sign in using the Sign in tab.')
    else:st.error(msg)
if not st.session_state.user:login();st.stop()
user=st.session_state.user
with st.sidebar:
 st.markdown('## 🏙️ CIVIC VISION');st.caption('Indore Municipal Corporation · Madhya Pradesh');st.write('Signed in as **'+user['full_name']+'**');st.caption('Role: '+user['role'].title())
 pages=['Dashboard','Indore Ward Map & Zones','Submit Complaint','Complaint Registry','Emerging Issues','Model Evaluation','Reports']+(['Admin Panel'] if user['role']=='admin' else [])
 page=st.radio('Navigation',pages,label_visibility='collapsed');st.divider();st.caption('Indore-themed synthetic demonstration data — not live IMC records.')
 if st.button('Sign out',use_container_width=True):st.session_state.user=None;st.rerun()
{'Dashboard':render_dashboard,'Indore Ward Map & Zones':render_ward_map,'Submit Complaint':render_submit,'Complaint Registry':render_complaints,'Emerging Issues':render_emerging,'Model Evaluation':render_model_evaluation,'Reports':render_reports,'Admin Panel':render_admin}[page](user)
