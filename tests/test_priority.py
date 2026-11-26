from services.priority import score_priority
def test_score_is_bounded():
 s,l,r,f=score_priority(5,5,10,30,'Drainage');assert 0<=s<=100;assert l in {'Critical','High','Medium','Low'};assert 'Score' in r
def test_higher_risk_not_lower_score():
 assert score_priority(5,5,10,20,'Drainage')[0]>score_priority(1,1,0,0,'Streetlights')[0]
