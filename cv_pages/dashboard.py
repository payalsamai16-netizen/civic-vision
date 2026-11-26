import streamlit as st
import plotly.express as px
from services.analytics import get_complaints,metrics,detect_emerging_issues
def render_dashboard(user):
 st.markdown('<div class="cv-header"><h1>Indore Civic Intelligence Dashboard</h1><p>Ward-level civic intelligence for Indore, Madhya Pradesh.</p></div>',unsafe_allow_html=True);df=get_complaints()
 if df.empty:st.info('No complaints yet.');return
 with st.expander('Filter dashboard'):
  a,b,c=st.columns(3);cats=a.multiselect('Category',sorted(df.category.unique()));wards=b.multiselect('Ward',sorted(df.ward.unique()));statuses=c.multiselect('Status',sorted(df.status.unique()))
 f=df.copy()
 if cats:f=f[f.category.isin(cats)]
 if wards:f=f[f.ward.isin(wards)]
 if statuses:f=f[f.status.isin(statuses)]
 m=metrics(f)
 for col,label,val in zip(st.columns(5),['Total complaints','Pending','Resolved','Critical / High','Resolution rate'],[m['total'],m['pending'],m['resolved'],m['urgent'],f"{m['resolution_rate']}%"]):col.metric(label,val)
 st.caption(f"Average resolution time: {m['avg_resolution_days']} days, among resolved records with usable timestamps.")
 a,b=st.columns(2);a.plotly_chart(px.bar(f.category.value_counts().rename_axis('Category').reset_index(name='Complaints'),x='Category',y='Complaints',title='Complaints by category'),use_container_width=True);b.plotly_chart(px.bar(f.ward.value_counts().rename_axis('Ward').reset_index(name='Complaints'),x='Ward',y='Complaints',title='Ward-wise complaint volume'),use_container_width=True)
 c,d=st.columns(2);daily=f.groupby('complaint_date').size().reset_index(name='Complaints').sort_values('complaint_date');c.plotly_chart(px.line(daily,x='complaint_date',y='Complaints',title='Complaint trend'),use_container_width=True);d.plotly_chart(px.density_heatmap(f,x='ward',y='category',title='Ward × category heatmap',color_continuous_scale='Blues'),use_container_width=True)
 st.subheader('Emerging issue alerts');alerts=detect_emerging_issues(f)
 if alerts:
  for x in alerts[:6]:st.warning(f"**{x['category']} — {x['ward']}**: {x['current_count']} reports. {x['explanation']}")
 else:st.success('No issue met the configured alert threshold in the filtered data.')
 st.caption('All starter records are synthetic and Indore-themed for demonstration only. They are not live IMC data, verified incidents, or official geographic boundaries.')
