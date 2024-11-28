from transformers import BertTokenizer, TFAutoModelForSequenceClassification
from sklearn.model_selection import train_test_split
from datasets import Dataset
import pandas as pd
from sklearn.metrics import accuracy_score
import tensorflow as tf

# Load and preprocess dataset
df = pd.read_csv('Dataset/banking_intents_dataset.csv')
if 'query' not in df.columns or 'intent' not in df.columns:
    raise ValueError("Dataset must contain 'query' and 'intent' columns.")

# Map intents to numeric values
intent_mapping = {intent: idx for idx, intent in enumerate(df['intent'].unique())}
df['intent_label'] = df['intent'].map(intent_mapping)

train_texts, val_texts, train_labels, val_labels = train_test_split(
    df['query'], df['intent_label'], test_size=0.2, random_state=42
)

# Tokenizer and model
tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
model = TFAutoModelForSequenceClassification.from_pretrained(
    'bert-base-uncased', num_labels=len(intent_mapping)
)

# Tokenization
def tokenize_function(texts, labels):
    encodings = tokenizer(
        list(texts), truncation=True, padding='max_length', max_length=32, return_tensors="tf"
    )
    return encodings, tf.convert_to_tensor(labels)

train_encodings, train_labels_tensor = tokenize_function(train_texts, train_labels)
val_encodings, val_labels_tensor = tokenize_function(val_texts, val_labels)

# Compile and train the model
optimizer = tf.keras.optimizers.Adam(learning_rate=5e-5)
loss = tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True)
metrics = [tf.keras.metrics.SparseCategoricalAccuracy()]

model.compile(optimizer=optimizer, loss=loss, metrics=metrics)

# Train the model
model.fit(
    x={"input_ids": train_encodings["input_ids"], "attention_mask": train_encodings["attention_mask"]},
    y=train_labels_tensor,
    validation_data=(
        {"input_ids": val_encodings["input_ids"], "attention_mask": val_encodings["attention_mask"]},
        val_labels_tensor
    ),
    epochs=3,
    batch_size=8
)

# Save the model
model.save_pretrained('./banking_nlp_model')
tokenizer.save_pretrained('./banking_nlp_model')

# Prediction function
def predict_intent(query):
    inputs = tokenizer(
        query, return_tensors="tf", truncation=True, padding="max_length", max_length=32
    )
    logits = model(inputs).logits
    predicted_class_idx = tf.argmax(logits, axis=1).numpy()[0]
    return {idx: intent for intent, idx in intent_mapping.items()}[predicted_class_idx]

# Example usage
query = "What is my account balance?"
predicted_intent = predict_intent(query)
print(f"Predicted Intent: {predicted_intent}")
