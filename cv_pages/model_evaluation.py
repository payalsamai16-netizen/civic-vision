import streamlit as st,pandas as pd,plotly.express as px
from models.classifier import evaluate_model
def render_model_evaluation(user):
 st.title('NLP model evaluation');st.write('TF-IDF features + Logistic Regression, evaluated on a held-out stratified test split.')
 with st.spinner('Training and evaluating on synthetic demonstration data…'):r=evaluate_model()
 a,b,c=st.columns(3);a.metric('Held-out accuracy',f"{r['accuracy']:.1%}");b.metric('Training records',r['train_size']);c.metric('Test records',r['test_size']);st.caption('Metrics describe synthetic data only, not real municipal performance.')
 rep=r['report'];table=[{'Category':x,'Precision':rep[x]['precision'],'Recall':rep[x]['recall'],'F1-score':rep[x]['f1-score'],'Support':int(rep[x]['support'])} for x in r['labels']];st.dataframe(pd.DataFrame(table).style.format({'Precision':'{:.2f}','Recall':'{:.2f}','F1-score':'{:.2f}'}),use_container_width=True,hide_index=True)
 st.plotly_chart(px.imshow(pd.DataFrame(r['matrix'],index=r['labels'],columns=r['labels']),text_auto=True,aspect='auto',labels={'x':'Predicted category','y':'Actual category','color':'Count'},title='Confusion matrix'),use_container_width=True)
 st.subheader('How it works');st.markdown('1. Text is lowercased and represented with TF-IDF word and bigram features.\n2. Logistic Regression predicts the category.\n3. The maximum class probability is a confidence estimate, not a guarantee.\n4. Real use requires representative reviewed labels and new evaluation.')
