
import streamlit as st, joblib, string
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer

nltk.download('stopwords'); nltk.download('punkt'); nltk.download('punkt_tab')

model = joblib.load('spam_model.pkl')
tfidf = joblib.load('tfidf_vectorizer.pkl')
stop_words = set(stopwords.words('english'))
stemmer = PorterStemmer()

def preprocess_text(text):
    tokens = word_tokenize(text.lower())
    tokens = [w for w in tokens if w not in string.punctuation and w not in stop_words]
    return ' '.join(stemmer.stem(w) for w in tokens)

st.title('Spam SMS Detector')
msg = st.text_area('Enter an SMS message')
if st.button('Check') and msg.strip():
    vec = tfidf.transform([preprocess_text(msg)])
    prob = model.predict_proba(vec)[0][1]
    if prob >= 0.5:
        st.error(f'SPAM ({prob:.0%} confidence)')
    else:
        st.success(f'Not spam ({1 - prob:.0%} confidence)')
