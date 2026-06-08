# model.py
# I am building a machine learning model using IPL match data
# I downloaded this dataset from Kaggle
# The model predicts whether the toss winner will also win the match
# I am using Logistic Regression because it is simple and beginner friendly

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix

# -------------------------------------------------------
# Step 1 : Load the dataset
# -------------------------------------------------------

print("Loading the dataset...")

df = pd.read_csv("IPL MATCHES DATASET.csv")

print("Total rows in dataset:", len(df))

# -------------------------------------------------------
# Step 2 : Clean the data
# -------------------------------------------------------

# Remove rows where winner is missing
# Those are matches with no result like rain affected games
print("\nCleaning the data...")

before = len(df)
df = df.dropna(subset=["winner"])

# Reset index after removing rows
# This makes sure row numbers are 0,1,2,3 without any gaps
df = df.reset_index(drop=True)

after = len(df)
print("Rows before cleaning:", before)
print("Rows after cleaning:", after)
print("Removed rows:", before - after)

# -------------------------------------------------------
# Step 3 : Create features
# -------------------------------------------------------

# I only use information that is available BEFORE the match starts
# Features that come from the result itself would give wrong 100% accuracy
# because the model would already know the answer

print("\nCreating features...")

# Feature 1 : Did the toss winner choose to bat?
# 1 = chose to bat, 0 = chose to field
# This is decided before the match starts so it is safe to use
df["toss_bat"] = 0
for i in range(len(df)):
    if df.loc[i, "toss_decision"] == "bat":
        df.loc[i, "toss_bat"] = 1

# Feature 2 : Is the match played in a big city?
# Big IPL cities like Mumbai, Chennai, Bangalore usually have
# more experienced home crowds which can affect the result
# 1 = big city, 0 = other city
big_cities = ["Mumbai", "Chennai", "Bangalore", "Kolkata", "Delhi", "Hyderabad"]
df["big_city"] = 0
for i in range(len(df)):
    city = str(df.loc[i, "city"])
    for c in big_cities:
        if c in city:
            df.loc[i, "big_city"] = 1

# Feature 3 : Is the match in the first half of the season?
# IPL seasons usually have matches from March to May
# Teams tend to play differently early vs late in season
# I use the match id as a rough indicator
# Lower id = earlier in season = 1, Higher id = later = 0
middle_point = df["id"].median()
df["early_season"] = 0
for i in range(len(df)):
    if df.loc[i, "id"] <= middle_point:
        df.loc[i, "early_season"] = 1

# Target : Did the toss winner also win the match?
# 1 = toss winner won the match
# 0 = toss winner lost the match
df["target"] = 0
for i in range(len(df)):
    if df.loc[i, "toss_winner"] == df.loc[i, "winner"]:
        df.loc[i, "target"] = 1

print("Features created successfully")
print("\nSample of features:")
print(df[["toss_bat", "big_city", "early_season", "target"]].head(10).to_string(index=False))

print("\nToss winner also won the match:", df["target"].sum(), "times")
print("Toss winner lost the match:", (df["target"] == 0).sum(), "times")

# -------------------------------------------------------
# Step 4 : Split into training and testing
# -------------------------------------------------------

print("\nSplitting data...")

X = df[["toss_bat", "big_city", "early_season"]]
y = df["target"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("Training rows:", len(X_train))
print("Testing rows:", len(X_test))

# -------------------------------------------------------
# Step 5 : Train the model
# -------------------------------------------------------

print("\nTraining the model...")

model = LogisticRegression()
model.fit(X_train, y_train)

print("Training complete!")

# -------------------------------------------------------
# Step 6 : Test the model
# -------------------------------------------------------

print("\nTesting the model...")

y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
f1       = f1_score(y_test, y_pred, zero_division=0)
cm       = confusion_matrix(y_test, y_pred)

print("\n--- Model Results ---")
print("Accuracy Score:", round(accuracy, 2))
print("The model was correct", round(accuracy * 100), "% of the time")

print("\nF1 Score:", round(f1, 2))
print("F1 score shows how balanced the predictions are")

print("\nConfusion Matrix:")
print(cm)
print("\nHow to read this:")
print("Top left     - correctly predicted toss winner lost:", cm[0][0])
print("Top right    - predicted win but actually lost:", cm[0][1])
print("Bottom left  - predicted loss but actually won:", cm[1][0])
print("Bottom right - correctly predicted toss winner won:", cm[1][1])

# -------------------------------------------------------
# Step 7 : Predict a new match
# -------------------------------------------------------

print("\n--- Predicting a new match ---")
print("Scenario: toss winner chose to bat, big city, early season")

new_match = pd.DataFrame([{
    "toss_bat":     1,
    "big_city":     1,
    "early_season": 1
}])

result        = model.predict(new_match)[0]
probabilities = model.predict_proba(new_match)[0]

if result == 1:
    print("Prediction: Toss winner will win the match")
else:
    print("Prediction: Toss winner will lose the match")

print("Probability of winning:", round(probabilities[1] * 100), "%")
print("Probability of losing:", round(probabilities[0] * 100), "%")

print("\nDone!")
