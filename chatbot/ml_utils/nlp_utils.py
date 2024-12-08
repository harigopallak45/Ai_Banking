import pandas as pd
import difflib
import tensorflow as tf
from transformers import TFAutoModelForSequenceClassification, BertTokenizer

# Load CSV data into DataFrame (ensure the correct path is specified)
df = pd.read_csv('Dataset/banking_intents_dataset.csv')

# Load the saved model and tokenizer (ensure the paths to the model are correct)
model = TFAutoModelForSequenceClassification.from_pretrained('./banking_nlp_model')
tokenizer = BertTokenizer.from_pretrained('./banking_nlp_model')

# Map numeric labels back to intents
intent_mapping = {
    0: 'balance_inquiry',
    1: 'fund_transfer',
    2: 'bill_payment',
    3: 'fraud_alert',
    # Add more intents as per your CSV dataset
}


# Function to get the closest match for a user query from the CSV data
def get_intent_from_csv(query):
    # Extract queries from the CSV
    queries = df['query'].tolist()

    # Find the best match using fuzzy matching (difflib)
    best_match = difflib.get_close_matches(query, queries, n=1, cutoff=0.6)

    if best_match:
        matched_query = best_match[0]
        # Retrieve intent associated with the matched query
        intent = df.loc[df['query'] == matched_query, 'intent'].values[0]
        return intent, matched_query
    else:
        return None, None


# Function to predict the intent using a pre-trained model (e.g., BERT)
def get_intent_from_model(query):
    # Tokenize input query and convert to tensor format
    inputs = tokenizer(query, return_tensors="tf", truncation=True, padding="max_length", max_length=32)

    # Get model logits (raw predictions)
    logits = model(inputs).logits

    # Get the index of the highest logit (predicted class)
    predicted_class_idx = tf.argmax(logits, axis=1).numpy()[0]

    # Map the predicted class index to the corresponding intent label
    return intent_mapping[predicted_class_idx]


# Hybrid function to get intent (fuzzy match first, then model if needed)
def get_intent(query):
    # First, try to match the query using fuzzy matching with CSV
    intent, matched_query = get_intent_from_csv(query)

    if intent:
        return intent, matched_query  # Return matched intent from CSV

    # If no good match found, fallback to BERT model for classification
    print("No close match found, using model...")
    return get_intent_from_model(query), query

# Predict intent using the trained model
def predict_intent(query):
    # Tokenize input query and convert to tensor format
    inputs = tokenizer(query, return_tensors="tf", truncation=True, padding="max_length", max_length=32)

    # Get model logits (raw predictions)
    logits = model(inputs).logits

    # Get the index of the highest logit (predicted class)
    predicted_class_idx = tf.argmax(logits, axis=1).numpy()[0]

    # Map the predicted class index to the corresponding intent label
    return intent_mapping[predicted_class_idx]
