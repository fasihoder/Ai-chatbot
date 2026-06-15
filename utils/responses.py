import json
import random

with open("train_data.json", "r") as file:
    data = json.load(file)

def get_response(tag):
    for intent in data["intents"]:
        if intent["tag"] == tag:
            return random.choice(intent["responses"])