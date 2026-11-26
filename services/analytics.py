from datetime import date,datetime
import pandas as pd
from database.db import rows,execute
def get_complaints():return pd.DataFrame(rows('SELECT c.*,d.name AS department FROM complaints c LEFT JOIN departments d ON d.id=c.department_id ORDER BY c.complaint_date DESC,c.id DESC'))
def metrics(df):
 if df.empty:return {'total':0,'pending':0,'resolved':0,'urgent':0,'resolution_rate':0,'avg_resolution_days':0}
 res=df[df.status=='Resolved'];days=[]
 for _,r in res.iterrows():
  try:days.append(max(0,(pd.to_datetime(r.resolved_at)-pd.to_datetime(r.created_at)).total_seconds()/86400))
  except Exception:pass
 return {'total':len(df),'pending':int((df.status!='Resolved').sum()),'resolved':len(res),'urgent':int(df.priority.isin(['Critical','High']).sum()),'resolution_rate':round(len(res)/len(df)*100,1),'avg_resolution_days':round(sum(days)/len(days),1) if days else 0}
def detect_emerging_issues(df=None,persist=False):
 if df is None:df=get_complaints()
 if df.empty:return []
 dates=pd.to_datetime(df.complaint_date,errors='coerce');today=pd.Timestamp(date.today());start=today-pd.Timedelta(days=13);base_start=start-pd.Timedelta(days=28);cur=df[(dates>=start)&(dates<=today)];base=df[(dates>=base_start)&(dates<start)];out=[]
 for (cat,ward),g in cur.groupby(['category','ward']):
  n=len(g);b=len(base[(base.category==cat)&(base.ward==ward)]);expected=max(1,b/2)
  if n>=5 and n>=expected*2:out.append({'category':cat,'ward':ward,'current_count':n,'baseline_count':b,'window_start':start.date().isoformat(),'window_end':today.date().isoformat(),'explanation':f'{n} reports in the latest 14 days versus {b} in the preceding 28 days (normalized baseline ≈{expected:.1f}/14 days). Threshold: ≥5 current reports and ≥2× baseline.'})
 out.sort(key=lambda x:(x['current_count']/max(1,x['baseline_count']/2),x['current_count']),reverse=True)
 if persist:
  for a in out:execute('INSERT OR IGNORE INTO emerging_issues(issue_key,category,ward,current_count,baseline_count,window_start,window_end,explanation,created_at) VALUES(?,?,?,?,?,?,?,?,?)',(a['category']+'|'+a['ward'],a['category'],a['ward'],a['current_count'],a['baseline_count'],a['window_start'],a['window_end'],a['explanation'],datetime.now().isoformat(timespec='seconds')))
 return out
