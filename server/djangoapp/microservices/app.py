from flask import Flask, jsonify
from sentiment_score import classify

app = Flask(__name__)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/analyze/<path:text>")
def analyze(text):
    return jsonify(sentiment=classify(text))
