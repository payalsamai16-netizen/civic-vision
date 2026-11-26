import streamlit as st
from database.db import rows
from services.auth import create_user
def render_admin(user):
 if user['role']!='admin':st.error('Administrator access required.');return
 st.title('Administrator panel');t1,t2,t3=st.tabs(['User accounts','Complaint history','Saved issue alerts'])
 with t1:
  st.dataframe(rows('SELECT id,full_name,username,role,created_at FROM users ORDER BY id'),use_container_width=True,hide_index=True)
  with st.form('create_admin_user'):
   name=st.text_input('Full name');username=st.text_input('Username');password=st.text_input('Temporary password (8+ characters)',type='password');role=st.selectbox('Role',['user','admin']);go=st.form_submit_button('Create account')
  if go:
   ok,msg=create_user(name.strip(),username.strip(),password,role);st.success(msg) if ok else st.error(msg)
 with t2:st.dataframe(rows('SELECT h.id,c.complaint_code,h.old_status,h.new_status,h.note,u.username AS changed_by,h.changed_at FROM complaint_history h JOIN complaints c ON c.id=h.complaint_id LEFT JOIN users u ON u.id=h.changed_by ORDER BY h.changed_at DESC LIMIT 500'),use_container_width=True,hide_index=True)
 with t3:
  x=rows('SELECT category,ward,current_count,baseline_count,window_start,window_end,explanation,alert_status,created_at FROM emerging_issues ORDER BY created_at DESC LIMIT 200');st.dataframe(x,use_container_width=True,hide_index=True) if x else st.info('No saved alerts yet. Open Emerging Issues to run detection.')
