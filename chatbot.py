import json
import random

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression

# Load training data
with open("train_data.json", "r") as file:
    data = json.load(file)

sentences = []
labels = []

# Prepare data
for intent in data["intents"]:
    for pattern in intent["patterns"]:
        sentences.append(pattern)
        labels.append(intent["tag"])

# Convert text into vectors
vectorizer = CountVectorizer()

X = vectorizer.fit_transform(sentences)

# Train AI model
model = LogisticRegression(max_iter=1000)

model.fit(X, labels)

# Response function
def chatbot_response(user_input):

    user_input = user_input.lower()

    # Calculator support
    try:
        if any(op in user_input for op in ['+', '-', '*', '/']):
            result = eval(user_input)
            return f"The answer is {result}"
    except:
        pass

    # Transform user input
    user_input_vector = vectorizer.transform([user_input])

    # Predict intent
    prediction = model.predict(user_input_vector)[0]

    # Prediction confidence
    probability = model.predict_proba(user_input_vector)

    probas = probability[0]
    confidence = max(probas)

    # Use combined rule: accept if absolute confidence is reasonably high OR
    # the top prediction is clearly higher than the runner-up. This helps
    # when many intent classes distribute probabilities thinly.
    if len(probas) > 1:
        sorted_probas = sorted(probas)
        second_best = sorted_probas[-2]
        ratio = confidence / (second_best + 1e-9)
    else:
        ratio = float('inf')

    if confidence < 0.15 and ratio < 1.5:
        return "Sorry, I don't understand that question."

    # Find response
    for intent in data["intents"]:
        if intent["tag"] == prediction:
            return random.choice(intent["responses"])

    return "Sorry, something went wrong."