import nltk
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize

stemmer = PorterStemmer()

nltk.download('punkt')

def preprocess(text):
    words = word_tokenize(text.lower())
    words = [stemmer.stem(word) for word in words]
    return words