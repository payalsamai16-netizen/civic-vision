import streamlit as st,pandas as pd
from datetime import datetime
from services.analytics import get_complaints,metrics,detect_emerging_issues
def render_reports(user):
 st.title('Reports and recommendations');df=get_complaints()
 if df.empty:st.info('No data available.');return
 a,b,c=st.columns(3);start=a.date_input('From date',pd.to_datetime(df.complaint_date).min().date());end=b.date_input('To date',pd.to_datetime(df.complaint_date).max().date());cats=c.multiselect('Categories',sorted(df.category.unique()))
 if start>end:st.error('Start date must be on or before end date.');return
 f=df[(pd.to_datetime(df.complaint_date).dt.date>=start)&(pd.to_datetime(df.complaint_date).dt.date<=end)]
 if cats:f=f[f.category.isin(cats)]
 m=metrics(f);st.subheader('Summary');st.write(f"For **{start} to {end}**, {m['total']} complaints were recorded; {m['resolved']} are resolved ({m['resolution_rate']}%), and {m['urgent']} are Critical/High priority.")
 urgent=f[f.priority.isin(['Critical','High'])].sort_values('priority_score',ascending=False);st.subheader('Critical and high-priority complaints');st.dataframe(urgent[['complaint_code','title','category','ward','priority','priority_score','status','department']],use_container_width=True,hide_index=True)
 recurring=f.groupby(['ward','category']).size().reset_index(name='complaints').sort_values('complaints',ascending=False).head(10);st.subheader('Recurring areas');st.dataframe(recurring,use_container_width=True,hide_index=True);st.subheader('Rule-based recommendations')
 if not urgent.empty:st.write('- Review the highest-scoring Critical/High cases first, especially safety risk scores of 4–5.')
 if not recurring.empty:st.write(f"- Review repeated reports in **{recurring.iloc[0]['ward']}** for **{recurring.iloc[0]['category']}** and verify whether they share an underlying cause.")
 if m['pending']:st.write(f"- Assign owners and review aging for {m['pending']} unresolved complaints.")
 if detect_emerging_issues(f):st.write('- Investigate frequency-based emerging-issue signals and verify them with field evidence.')
 st.caption('Recommendations are triage suggestions, not verified findings.');st.download_button('Download filtered complaints CSV',f.to_csv(index=False).encode('utf-8-sig'),file_name=f"civic_vision_report_{datetime.now():%Y%m%d_%H%M}.csv",mime='text/csv',type='primary')
 summary=pd.DataFrame([{'metric':k,'value':v} for k,v in m.items()]);st.download_button('Download summary CSV',summary.to_csv(index=False).encode(),file_name='civic_vision_summary.csv',mime='text/csv')
