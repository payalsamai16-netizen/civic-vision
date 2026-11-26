import random
from datetime import date, timedelta
import pandas as pd
from config import CATEGORIES, WARDS

TEXTS = {
    'Roads': [
        'A large pothole has damaged the road near the market',
        'Road surface is broken and vehicles are swerving',
        'A deep pothole is creating an accident risk',
        'Footpath paving is broken near the bus stop',
    ],
    'Garbage': [
        'Garbage has not been collected for several days',
        'Overflowing bins are attracting stray animals',
        'Waste is dumped near the residential lane',
        'Community waste point needs collection and cleaning',
    ],
    'Drainage': [
        'Drain is blocked and wastewater is overflowing',
        'Waterlogging occurs after even light rain',
        'Open drain near homes is unsafe',
        'Stormwater drain needs desilting before the next rain',
    ],
    'Water Supply': [
        'There has been no water supply since yesterday',
        'Water pipe is leaking and wasting clean water',
        'Tap water is dirty and has an unusual smell',
        'Low water pressure is affecting several homes',
    ],
    'Streetlights': [
        'Streetlight is not working on the main road',
        'Dark lane creates a safety concern at night',
        'Several lamps have been out for a week',
    ],
    'Sanitation': [
        'Public area is dirty and needs cleaning',
        'Blocked public toilet requires urgent maintenance',
        'Unhygienic conditions near the community area',
    ],
    'Public Infrastructure': [
        'A damaged footpath is difficult for elderly people',
        'A broken railing creates a public safety risk',
        'Park equipment is damaged and unsafe',
        'A damaged road divider needs repair',
    ],
}
DEPT = {
    'Roads': 'Public Works Department',
    'Garbage': 'Solid Waste Management',
    'Drainage': 'Water Works & Drainage',
    'Water Supply': 'Water Works & Drainage',
    'Streetlights': 'Electrical & Mechanical',
    'Sanitation': 'Health & Sanitation',
    'Public Infrastructure': 'Building & Infrastructure',
}
LANDMARKS = [
    'near Rajwada', 'near Sarafa Bazaar', 'Vijay Nagar main road',
    'near Palasia Square', 'Bhawarkua intersection', 'AB Road service lane',
    'near Annapurna Temple', 'near Sudama Nagar', 'Scheme 54 residential lane',
    'near Khajrana area', 'Super Corridor service road', 'near Chandan Nagar market',
    'near Banganga railway crossing', 'near Malharganj market', 'Nipania residential area',
    'near Gita Bhavan', 'near Navlakha bus stand', 'near Sukhliya main road',
    'near Bhagirathpura community lane', 'near Choithram crossing',
]

def generate_dataset(n=600, seed=17):
    """Create clearly synthetic Indore-themed demo records; not real IMC complaints."""
    r = random.Random(seed)
    today = date.today()
    out = []
    ward_by_name = {name: ward for name, ward in zip(
        ['Bhagirathpura', 'Sukhliya', 'Vijay Nagar', 'Chandan Nagar', 'Banganga', 'Nipaniya'],
        [WARDS[10], WARDS[32], WARDS[34], WARDS[1], WARDS[9], WARDS[35]])}
    for i in range(1, n + 1):
        cat = r.choice(CATEGORIES)
        ward = r.choice(WARDS)
        age = r.randint(0, 180)
        # Deliberate synthetic spikes to demonstrate the emerging-issue detector.
        if i <= 45:
            cat, ward, age = 'Drainage', WARDS[10], r.randint(0, 9)  # Ward 11 - Bhagirathpura
        elif i <= 75:
            cat, ward, age = 'Roads', WARDS[32], r.randint(10, 35)  # Ward 33 - Sukhliya
        elif i <= 95:
            cat, ward, age = 'Garbage', WARDS[34], r.randint(0, 13)  # Ward 35 - Lasudiya Mori
        d = today - timedelta(days=age)
        desc = r.choice(TEXTS[cat])
        sev = r.choices([1, 2, 3, 4, 5], [.08, .18, .3, .28, .16])[0]
        risk = r.choices([1, 2, 3, 4, 5], [.18, .2, .27, .22, .13])[0]
        if any(w in desc.lower() for w in ['unsafe', 'risk', 'overflowing']):
            risk = max(4, risk)
        score = min(100, round(sev * 9 + risk * 7 + r.randint(1, 10) * 2 + min(age, 30) * .5 + (10 if cat in ['Drainage', 'Water Supply', 'Roads', 'Public Infrastructure'] else 0)))
        priority = 'Critical' if score >= 78 or (sev >= 4 and risk == 5) else 'High' if score >= 60 else 'Medium' if score >= 40 else 'Low'
        status = r.choices(['Submitted', 'Under Review', 'In Progress', 'Resolved'], [.18, .19, .28, .35])[0]
        resolved = (d + timedelta(days=r.randint(1, 10))).isoformat() if status == 'Resolved' else None
        if resolved and resolved > today.isoformat():
            resolved = today.isoformat()
        landmark = r.choice(LANDMARKS)
        out.append({
            'complaint_id': i, 'title': desc[:75], 'description': desc, 'category': cat,
            'ward': ward, 'location': f'{ward} — {landmark}', 'date': d.isoformat(),
            'severity': sev, 'safety_risk': risk, 'status': status, 'priority': priority,
            'priority_score': score,
            'priority_reason': f'Severity {sev}/5; safety risk {risk}/5; age {age} days. Synthetic demo record.',
            'department': DEPT[cat], 'resolution_notes': 'Resolved by field team' if status == 'Resolved' else '',
            'resolved_at': resolved,
        })
    return pd.DataFrame(out)
