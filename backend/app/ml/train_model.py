import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

df = pd.read_csv('backend/app/ml/training_data.csv')
pipe = Pipeline([('tfidf', TfidfVectorizer()), ('clf', LogisticRegression(max_iter=500))])
pipe.fit(df['text'], df['label'])
joblib.dump(pipe, 'backend/app/ml/model.joblib')
print('saved')
