from functools import lru_cache
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score,classification_report,confusion_matrix
from services.synthetic_data import generate_dataset
from config import CATEGORIES
@lru_cache(maxsize=1)
def get_model():
 d=generate_dataset(1200,91); m=Pipeline([('tfidf',TfidfVectorizer(stop_words='english',ngram_range=(1,2))),('classifier',LogisticRegression(max_iter=1000,class_weight='balanced',random_state=42))]);m.fit(d.description,d.category);return m
def classify(text):
 m=get_model();p=m.predict_proba([text])[0];i=int(p.argmax());return str(m.classes_[i]),float(p[i])
def evaluate_model():
 d=generate_dataset(1200,91);xtr,xte,ytr,yte=train_test_split(d.description,d.category,test_size=.2,random_state=42,stratify=d.category);m=Pipeline([('tfidf',TfidfVectorizer(stop_words='english',ngram_range=(1,2))),('classifier',LogisticRegression(max_iter=1000,class_weight='balanced',random_state=42))]);m.fit(xtr,ytr);pred=m.predict(xte)
 return {'accuracy':accuracy_score(yte,pred),'report':classification_report(yte,pred,output_dict=True,zero_division=0),'matrix':confusion_matrix(yte,pred,labels=CATEGORIES),'labels':CATEGORIES,'train_size':len(xtr),'test_size':len(xte)}
