def score_priority(severity,safety_risk,similar_count,age_days,category):
 f={'severity':min(5,max(1,int(severity)))*9,'safety risk':min(5,max(1,int(safety_risk)))*7,'similar complaints':min(10,max(0,int(similar_count)))*2,'age':min(30,max(0,int(age_days)))*.5,'infrastructure impact':10 if category in ['Roads','Drainage','Water Supply','Public Infrastructure'] else 0}
 score=min(100,round(sum(f.values()))); level='Critical' if score>=78 or (severity>=4 and safety_risk>=5) else 'High' if score>=60 else 'Medium' if score>=40 else 'Low'
 reason=f'Score {score}/100. Contributions: '+', '.join(f'{k}={v:g}' for k,v in f.items())+'. Bands: Critical ≥78, High ≥60, Medium ≥40, otherwise Low.'
 return score,level,reason,f
