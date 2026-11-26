import streamlit as st
from datetime import datetime
from config import CATEGORIES,STATUSES,PRIORITIES
from database.db import rows,execute
from services.analytics import get_complaints
def render_complaints(user):
 st.title('Complaint registry');df=get_complaints()
 if df.empty:st.info('No complaints available.');return
 a,b,c,d=st.columns(4);search=a.text_input('Search title, ID, location');priority=b.multiselect('Priority',PRIORITIES);category=c.multiselect('Category',CATEGORIES);status=d.multiselect('Status',STATUSES);f=df.copy()
 if search:f=f[f.astype(str).apply(lambda x:x.str.contains(search,case=False,na=False)).any(axis=1)]
 if priority:f=f[f.priority.isin(priority)]
 if category:f=f[f.category.isin(category)]
 if status:f=f[f.status.isin(status)]
 cols=['complaint_code','title','category','ward','priority','priority_score','status','department','complaint_date'];st.dataframe(f[cols],use_container_width=True,hide_index=True);st.caption(f'Showing {len(f)} of {len(df)} complaints.')
 if user['role']!='admin':
  with st.expander('My submitted complaints'):st.dataframe(f[f.user_id==user['id']][cols],use_container_width=True,hide_index=True)
  return
 st.subheader('Update complaint');opts={f"{r.complaint_code} — {r.title[:45]}":int(r.id) for r in f.itertuples()}
 if not opts:st.info('No matches.');return
 chosen=st.selectbox('Select complaint',list(opts));rec=df[df.id==opts[chosen]].iloc[0]
 with st.form('update'):
  ns=st.selectbox('Status',STATUSES,index=STATUSES.index(rec.status));departments=rows('SELECT id,name FROM departments ORDER BY name');names=[x['name'] for x in departments];dept=st.selectbox('Assigned department',names,index=names.index(rec.department) if rec.department in names else 0);cat=st.selectbox('Reviewed category',CATEGORIES,index=CATEGORIES.index(rec.category));notes=st.text_area('Resolution / review notes',value=rec.resolution_notes or '');save=st.form_submit_button('Save changes',type='primary')
 if save:
  now=datetime.now().isoformat(timespec='seconds');resolved=now if ns=='Resolved' else None;did=next(x['id'] for x in departments if x['name']==dept)
  execute('UPDATE complaints SET status=?,department_id=?,category=?,resolution_notes=?,updated_at=?,resolved_at=? WHERE id=?',(ns,did,cat,notes,now,resolved,int(rec.id)));execute('INSERT INTO complaint_history(complaint_id,old_status,new_status,note,changed_by,changed_at) VALUES(?,?,?,?,?,?)',(int(rec.id),rec.status,ns,notes,user['id'],now));st.success('Complaint updated.');st.rerun()
