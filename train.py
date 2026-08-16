import pandas as pd
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

from imblearn.over_sampling import RandomOverSampler


# =========================
# Load Dataset
# =========================

df = pd.read_csv("dataset/final_resumes.csv")

print("Dataset loaded")


# =========================
# Handle Missing Values
# =========================

df['cleaned'] = df['cleaned'].fillna('')
df['label'] = df['label'].fillna(0)

# Remove empty resumes
df = df[df['cleaned'].str.strip() != '']

print("Missing values handled")
print("Total records:", len(df))


# =========================
# Features & Labels
# =========================

X = df['cleaned']
y = df['label']


# =========================
# Train-Test Split
# =========================

X_train_text, X_test_text, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Data split completed")

print("\nOriginal Training Distribution:")
print(y_train.value_counts())

print("\nOriginal Test Distribution:")
print(y_test.value_counts())


# =========================
# TF-IDF Vectorization
# =========================
# Fit the vectorizer ONLY on training data
# to prevent data leakage.

vectorizer = TfidfVectorizer(
    max_features=15000,
    stop_words='english',
    ngram_range=(1, 3),
    min_df=2
)

X_train_vectorized = vectorizer.fit_transform(X_train_text)
X_test_vectorized = vectorizer.transform(X_test_text)

print("TF-IDF vectorization completed")


# =========================
# Balance Training Dataset
# =========================
# Oversampling is applied ONLY to
# the training data.

ros = RandomOverSampler(random_state=42)

X_train_resampled, y_train_resampled = ros.fit_resample(
    X_train_vectorized,
    y_train
)

print("\nBalanced Training Dataset:")
print(pd.Series(y_train_resampled).value_counts())


# =========================
# Train Model
# =========================

model = LogisticRegression(
    max_iter=3000,
    class_weight='balanced',
    random_state=42
)

model.fit(
    X_train_resampled,
    y_train_resampled
)

print("\nModel trained successfully")


# =========================
# Prediction
# =========================

y_pred = model.predict(X_test_vectorized)


# =========================
# Evaluation
# =========================

accuracy = accuracy_score(
    y_test,
    y_pred
)

print("\n=========================")
print("RESULTS")
print("=========================")

print(f"Test Accuracy: {accuracy * 100:.2f}%")

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred
    )
)


# =========================
# Save Model
# =========================

with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

with open("vectorizer.pkl", "wb") as f:
    pickle.dump(vectorizer, f)

print("\nModel saved as model.pkl")
print("Vectorizer saved as vectorizer.pkl")
print("Training completed successfully")