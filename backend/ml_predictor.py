import os
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

MODEL_PATH = "../data/churn_model.pkl"

def train_model(X, y):
    """
    Trains a Random Forest classifier for churn prediction.
    Saves the trained model to disk.
    """
    print("Training Random Forest model...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    score = model.score(X_test, y_test)
    print(f"Model trained with test accuracy: {score:.2f}")
    
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    return model

def load_or_train_model(X, y=None):
    """
    Loads an existing model or trains a new one if it doesn't exist.
    """
    if os.path.exists(MODEL_PATH):
        print("Loading existing model...")
        return joblib.load(MODEL_PATH)
    else:
        if y is not None:
            return train_model(X, y)
        else:
            raise ValueError("No model found and no labels provided to train one.")

def predict_churn_risk(model, X):
    """
    Returns the probability of churn (class 1).
    """
    # predict_proba returns probabilities for class 0 and class 1.
    probs = model.predict_proba(X)
    # We want the probability of class 1 (churn)
    churn_probs = probs[:, 1]
    return churn_probs
