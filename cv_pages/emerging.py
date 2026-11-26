import streamlit as st,pandas as pd,plotly.express as px
from services.analytics import get_complaints,detect_emerging_issues
def render_emerging(user):
 st.title('Emerging civic issue detection');st.write('Compares the latest 14 days with the preceding 28 days, normalized to a 14-day baseline.');alerts=detect_emerging_issues(get_complaints(),persist=user['role']=='admin')
 if not alerts:st.success('No category-and-ward combination met the configured threshold.')
 else:
  for a in alerts:st.warning(f"**{a['category']} · {a['ward']}** — {a['current_count']} recent reports\n\n{a['explanation']}")
  st.plotly_chart(px.bar(pd.DataFrame(alerts),x='ward',y='current_count',color='category',barmode='group',title='Detected issue signals by ward'),use_container_width=True)
 st.subheader('Detection rule');st.markdown('- Current window: latest 14 calendar days.\n- Baseline: preceding 28 days divided by two.\n- Alert condition: at least 5 current complaints and at least 2× normalized baseline.\n- This is a frequency heuristic, not a causal conclusion or verified emergency.');st.caption('Synthetic data contains an intentionally planted pattern for demonstration.')
