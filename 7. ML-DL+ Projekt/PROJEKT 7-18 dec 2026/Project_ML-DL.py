#######################################################################################
# Project ML-DL: Predict with machine learning - Telco Customer Churn Prediction
# Period: December 7–18, 2026
# Dataset: telco_churn.csv (Telco Customer Churn)
#_**************************************************************************************


# For the next two weeks you work on your own machine learning project. You choose one of
# three real datasets, clean it, explore it, train and compare models, and then give a clear
# recommendation. Everything you need has been covered in Data analysis & visualisation
# (pandas, cleaning, charts, source criticism) and in the machine learning lessons
# (regression, classification, scikit-learn). Nothing new is needed. If you get stuck, go back
# to the recordings, the lesson slides and the exercises first.
# You work individually and plan your own days.

# Telecom customers. 7 043 customers of a phone and internet company: 
# contract, services, charges and whether they left.

# Question: The company wants to know which customers are about to leave, 
# so they can offer them something before they do.

# Sources. Telecom: IBM sample data (Telco Customer Churn).

##############################################################################################

from pathlib import Path
import pandas as pd
df = pd.read_csv("telco_churn.csv")


#******************************************************************************
#                       Step 1: Understand the task
#*******************************************************************************
#
# Question (in my own words):
# Which phone and internet customers are likely to leave the company soon, so the business
# can proactively offer them targeted retention incentives before they cancel?
#
# Target (y) and problem type:
# y is Churn ("Yes" / "No", mapped to 1 / 0 for modeling).
# This is a binary classification problem.
#
# What happens if the model is wrong (which mistake is worse):

# - False Negative (predicted stay = 0, actual churn = 1): The company misses a customer who
#   actually leaves and loses recurring future revenue.

# - False Positive (predicted churn = 1, actual stay = 0): The company sends a retention offer
#   to a customer who would have stayed anyway, costing money on unnecessary incentives.
#
# Which mistake is worse:

# In a typical churn retention setup where the offer is relatively low-cost compared to losing
# a customer's ongoing revenue, a False Negative is generally worse because you lose the customer
# completely. However, if retention offers are expensive, too many False Positives can make the
# campaign unprofitable—so we must watch recall for churn=1 without ignoring overall precision/cost.



#**********************************************************************
#                   Step 2: Clean the data 
#**********************************************************************

# Look at the data before you change it: types, missing values, duplicates, strange values.
# Some problems are hidden: a number stored as text, or a value that is impossible in real life. 
# Fix what you find, and write down why you made each decision (remove, fill in, or keep).
#   Done when: every cleaning step has a short reason, and you can say 
#              how many rows you have before and after.
#------------------------------------------------------

#---------------------------------
# Step 2 -  Clean the data - code:
#---------------------------------

from pathlib import Path
import pandas as pd

DATA = Path(".")
df = pd.read_csv(DATA / "telco_churn.csv")

rows_before = len(df)
text_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()

# print("--- Shape & Columns ---")
# print(df.shape)
# print(df.columns.tolist())

# print("\n--- Missing values (explicit NaN) ---")
# print(df.isna().sum())

# print("\n--- Duplicate rows ---")
# print("Exact duplicate rows:", df.duplicated().sum())
# if "customerID" in df.columns:
#     print("Duplicate customerIDs:", df["customerID"].duplicated().sum())

# print("\n--- Numeric summary ---")
# print(df.describe())

# print("\n--- Unique values in text/categorical columns ---")
# for col in text_cols:
#     unique_vals = df[col].dropna().unique()
#     print(f"{col} ({len(unique_vals)} unique): {list(unique_vals[:10])}")

# Cleaning decisions and reasons:
df_clean = df.copy()

# 1. Convert TotalCharges to numeric: stored as text due to blank spaces (" ")
#    for new customers (tenure == 0). Set TotalCharges = 0.0 where tenure == 0
#    since no billing cycle has completed yet; drop any remaining invalid rows.
df_clean["TotalCharges"] = pd.to_numeric(df_clean["TotalCharges"], errors="coerce")
missing_total = df_clean["TotalCharges"].isna().sum()
# print(f"\nNon-numeric / missing TotalCharges after conversion: {missing_total}")
# print(
#     df_clean.loc[
#         df_clean["TotalCharges"].isna(),
#         ["tenure", "MonthlyCharges", "TotalCharges", "Churn"],
#     ]
# )

zero_tenure_mask = df_clean["TotalCharges"].isna() & (df_clean["tenure"] == 0)
df_clean.loc[zero_tenure_mask, "TotalCharges"] = 0.0
df_clean = df_clean.dropna(subset=["TotalCharges"]).copy()

# 2. Remove exact duplicates (if present) and strip stray whitespace in text columns.
df_clean = df_clean.drop_duplicates().copy()
for col in df_clean.select_dtypes(include=["object", "string"]).columns:
    df_clean[col] = df_clean[col].str.strip()

rows_after = len(df_clean)

# print("\n--- Row count summary ---")
# print(f"Rows before cleaning: {rows_before}")
# print(f"Rows after cleaning:  {rows_after}")
# print(f"Rows removed:         {rows_before - rows_after}")


#-----------------------------------------------------
# Output - Step 2 - Clean the data:
#------------------------------------------------------

# --- Shape & Columns ---
# (7043, 21)
# ['customerID', 'gender', 'SeniorCitizen', 'Partner', 'Dependents', 'tenure', 
# 'PhoneService', 'MultipleLines', 'InternetService', 'OnlineSecurity', 
# 'OnlineBackup', 'DeviceProtection', 'TechSupport', 'StreamingTV', 
# 'StreamingMovies', 'Contract', 'PaperlessBilling', 'PaymentMethod', 
# 'MonthlyCharges', 'TotalCharges', 'Churn']

# --- Missing values (explicit NaN) ---
# customerID          0
# gender              0
# SeniorCitizen       0
# Partner             0
# Dependents          0
# tenure              0
# PhoneService        0
# MultipleLines       0
# InternetService     0
# OnlineSecurity      0
# OnlineBackup        0
# DeviceProtection    0
# TechSupport         0
# StreamingTV         0
# StreamingMovies     0
# Contract            0
# PaperlessBilling    0
# PaymentMethod       0
# MonthlyCharges      0
# TotalCharges        0
# Churn               0
# dtype: int64

# --- Duplicate rows ---
# Exact duplicate rows: 0
# Duplicate customerIDs: 0

# --- Numeric summary ---
#        SeniorCitizen       tenure  MonthlyCharges
# count    7043.000000  7043.000000     7043.000000
# mean        0.162147    32.371149       64.761692
# std         0.368612    24.559481       30.090047
# min         0.000000     0.000000       18.250000
# 25%         0.000000     9.000000       35.500000
# 50%         0.000000    29.000000       70.350000
# 75%         0.000000    55.000000       89.850000
# max         1.000000    72.000000      118.750000

# --- Unique values in text/categorical columns ---
# customerID (7043 unique): ['7590-VHVEG', '5575-GNVDE', '3668-QPYBK', '7795-CFOCW', '9237-HQITU', '9305-CDSKC', '1452-KIOVK', '6713-OKOMC', '7892-POOKP', '6388-TABGU']
# gender (2 unique): ['Female', 'Male']
# Partner (2 unique): ['Yes', 'No']
# Dependents (2 unique): ['No', 'Yes']
# PhoneService (2 unique): ['No', 'Yes']
# MultipleLines (3 unique): ['No phone service', 'No', 'Yes']
# InternetService (3 unique): ['DSL', 'Fiber optic', 'No']
# OnlineSecurity (3 unique): ['No', 'Yes', 'No internet service']
# OnlineBackup (3 unique): ['Yes', 'No', 'No internet service']
# DeviceProtection (3 unique): ['No', 'Yes', 'No internet service']
# TechSupport (3 unique): ['No', 'Yes', 'No internet service']
# StreamingTV (3 unique): ['No', 'Yes', 'No internet service']
# StreamingMovies (3 unique): ['No', 'Yes', 'No internet service']
# Contract (3 unique): ['Month-to-month', 'One year', 'Two year']
# PaperlessBilling (2 unique): ['Yes', 'No']
# PaymentMethod (4 unique): ['Electronic check', 'Mailed check', 'Bank transfer (automatic)', 'Credit card (automatic)']
# TotalCharges (6531 unique): ['29.85', '1889.5', '108.15', '1840.75', '151.65', '820.5', '1949.4', '301.9', '3046.05', '3487.95']
# Churn (2 unique): ['No', 'Yes']

# Non-numeric / missing TotalCharges after conversion: 11
#       tenure  MonthlyCharges  TotalCharges Churn
# 488        0           52.55           NaN    No
# 753        0           20.25           NaN    No
# 936        0           80.85           NaN    No
# 1082       0           25.75           NaN    No
# 1340       0           56.05           NaN    No
# 3331       0           19.85           NaN    No
# 3826       0           25.35           NaN    No
# 4380       0           20.00           NaN    No
# 5218       0           19.70           NaN    No
# 6670       0           73.35           NaN    No
# 6754       0           61.90           NaN    No

# --- Row count summary ---
# Rows before cleaning: 7043
# Rows after cleaning:  7043
# Rows removed:         0
#-------------------------END of Step 2 --------------------




#**************************************************************************
#                   Step 3: Explore with charts
#***************************************************************************

# Make at least three charts that help answer your question, for example how y is spread,
# and how y differs between groups or changes with a feature. 
# Every chart has axis labels and a title, and a sentence under it about what it shows.
#   Done when: three charts, each with a written takeaway.

#--------------------------------------
# Step 3 - Explore with charts  - code.py:
#--------------------------------------

# import matplotlib.pyplot as plt

# # --------------------------------------------------------
# # Chart 1: Distribution of target variable (Churn)
# # Shows how many customers stayed ("No") vs. left ("Yes").
# # --------------------------------------------------------
# churn_counts = df_clean["Churn"].value_counts()

# fig, ax = plt.subplots(figsize=(6, 4))
# ax.bar(churn_counts.index, churn_counts.values)
# ax.set_title("Customer Churn Distribution")
# ax.set_xlabel("Churn")
# ax.set_ylabel("Number of Customers")
# plt.tight_layout()
# plt.show()

# # Takeaway sentence (what Chart 1 shows):
# takeaway_1 = (
#     "Most customers stay ('No'), while a smaller but substantial share leave ('Yes'), "
#     "so the target classes are imbalanced."
# )
# print("Chart 1 takeaway:", takeaway_1)


# # ------------------------------------------------------------------------------
# # Chart 2: Churn rate across contract types (Contract)
# # Compares percentage of churned customers between month-to-month, one-year,
# # and two-year contracts.
# # ------------------------------------------------------------------------------

# churn_rate_contract = (
#     df_clean.assign(churn_flag=(df_clean["Churn"] == "Yes").astype(int))
#     .groupby("Contract")["churn_flag"]
#     .mean()
#     * 100
# )

# fig, ax = plt.subplots(figsize=(6, 4))
# ax.bar(churn_rate_contract.index, churn_rate_contract.values)
# ax.set_title("Churn Rate by Contract Type")
# ax.set_xlabel("Contract Type")
# ax.set_ylabel("Churn Rate (%)")
# plt.tight_layout()
# plt.show()

# # Takeaway sentence (what Chart 2 shows):
# takeaway_2 = (
#     "Customers with month-to-month contracts churn at a much higher rate than "
#     "customers on one-year or two-year contracts."
# )
# print("Chart 2 takeaway:", takeaway_2)


# # ---------------------------------------------------------------------------
# # Chart 3: Tenure distribution by Churn status
# # Compares how long customers who stayed vs. left have been with the company.
# # ---------------------------------------------------------------------------

# stay_tenure = df_clean.loc[df_clean["Churn"] == "No", "tenure"]
# leave_tenure = df_clean.loc[df_clean["Churn"] == "Yes", "tenure"]

# fig, ax = plt.subplots(figsize=(6, 4))
# ax.boxplot([stay_tenure, leave_tenure], tick_labels=["No (Stayed)", "Yes (Churned)"])
# ax.set_title("Tenure by Churn Status")
# ax.set_xlabel("Churn")
# ax.set_ylabel("Tenure (Months)")
# plt.tight_layout()
# plt.show()

# # Takeaway sentence (what Chart 3 shows):
# takeaway_3 = (
#     "Customers who churn typically have much shorter tenure than those who stay, "
#     "showing higher early-stage churn risk."
# )
# print("Chart 3 takeaway:", takeaway_3)


#----------------------------------------
# Output - Step 3 - Explore with charts:
#----------------------------------------

# I saved three charts in the Projects folder....

# Written takeaway for all 3 charts:

# Chart 1 takeaway: Most customers stay ('No'), while a smaller but substantial share leave ('Yes'), 
#                   so the target classes are imbalanced.
# Chart 2 takeaway: Customers with month-to-month contracts churn at a much higher rate than customers 
#                   on one-year or two-year contracts.
# Chart 3 takeaway: Customers who churn typically have much shorter tenure than those who stay, 
#                   showing higher early-stage churn risk.


#-------------------------END of Step 3 --------------------



#***********************************************************************************
#                   Step 4: Prepare the data for a model
#***********************************************************************************

# Choose X and y. Turn text columns into numbers with one-hot encoding. 
# Split into training and test data (20 % test, random_state=42, and stratify=y for classification).
# For every feature, ask: would we know this before we know the answer? 
# A column that is calculated from y, or only known afterwards, does not belong in X.
#   Done when: X contains only numbers, and you can defend every column in it.


#-----------------------------------------------
# Step 4 - Prepare the data for a model - py.code:
#-----------------------------------------------

from sklearn.model_selection import train_test_split

# Separate target y (1 = churned, 0 = stayed) and raw feature columns
y = (df_clean["Churn"] == "Yes").astype(int)

# Drop Churn (target) and customerID (unique identifier, no predictive value)
feature_df = df_clean.drop(columns=["Churn", "customerID"], errors="ignore")

# One-hot encode categorical columns so X contains only numeric columns
X = pd.get_dummies(feature_df, drop_first=True, dtype=int)

# Split into 80% training and 20% test sets, stratified on y
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

# print("X shape:", X.shape)
# print("Numeric-only columns in X:", X.select_dtypes(exclude="number").shape[1] == 0)
# print("X_train shape:", X_train.shape, "| X_test shape:", X_test.shape)
# print("Churn rate overall:", round(y.mean(), 4))
# print("Churn rate train:  ", round(y_train.mean(), 4))
# print("Churn rate test:   ", round(y_test.mean(), 4))




#----------------------------------------
# Output - Step 4 - ...:
#----------------------------------------
# X shape: (7043, 30)
# Numeric-only columns in X: True
# X_train shape: (5634, 30) | X_test shape: (1409, 30)
# Churn rate overall: 0.2654
# Churn rate train:   0.2654
# Churn rate test:    0.2654

# For every feature, ask: would we know this before we know the answer?

# Feature timing check: All retained columns (demographics, tenure, contract type,services, 
# paperless billing, payment method, monthly and total charges) describe the customer's 
# state/account and do not contain post-churn outcomes or target leakage.


#-------------------------END of Step 4 --------------------




#**************************************************************************
#                   Step 5: Train a baseline
#***************************************************************************
# Start simple: LinearRegression for regression, LogisticRegression for classification. 
# This is the model the others have to beat.
#   Done when: you have a test score for the baseline.
    
#--------------------------------------
# Step 5 - Train a baseline  - code.py:
#--------------------------------------

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, recall_score

baseline_model = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LogisticRegression(max_iter=1000, random_state=42)),
])

baseline_model.fit(X_train, y_train)

y_train_pred_base = baseline_model.predict(X_train)
y_test_pred_base = baseline_model.predict(X_test)

base_train_acc = accuracy_score(y_train, y_train_pred_base)
base_test_acc = accuracy_score(y_test, y_test_pred_base)
base_test_recall = recall_score(y_test, y_test_pred_base)

# print("--- Step 5: Baseline (Logistic Regression) ---")
# print(f"Train accuracy: {base_train_acc:.4f}")
# print(f"Test accuracy:  {base_test_acc:.4f}")
# print(f"Test recall (Churn=1): {base_test_recall:.4f}")


#----------------------------------------
# Output - Step 5 - Train a baseline:
#----------------------------------------

# --- Step 5: Baseline (Logistic Regression) ---
# Train accuracy: 0.8065
# Test accuracy:  0.8070
# Test recall (Churn=1): 0.5668

#-------------------------END of Step 5 --------------------



#**************************************************************************
#                   Step 6: Compare more models
#***************************************************************************

# Train at least two other models from the course: 
#   a decision tree, k-nearest neighbours and/or a neural network (MLP). 
# Scale the data in a pipeline where the model needs it. 
# Try at least one setting per model, for example max_depth, k or hidden_layer_sizes.
#   Done when: at least three models, with scores in one table.

# Suggested models for Step 6 (alongside our baseline from Step 5):
#-----------------------------------------------------------------

# Decision Tree (DecisionTreeClassifier) — we will test two depths (max_depth=4 and max_depth=10). 
# Decision trees do not require StandardScaler.

# K-Nearest Neighbors (KNeighborsClassifier) — we will test n_neighbors=7 and n_neighbors=21 
# inside a Pipeline with StandardScaler.

# Neural Network (MLPClassifier) — we will test (32,) and (64, 32) hidden layers 
# inside a Pipeline with StandardScaler.

#----------------------------------------
# Step 6 - Compare more models  - code.py:
#----------------------------------------

from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier

models = {
    "Baseline: LogReg": Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(max_iter=1000, random_state=42)),
    ]),
    "DecisionTree (max_depth=4)": DecisionTreeClassifier(
        max_depth=4, random_state=42
    ),
    "DecisionTree (max_depth=10)": DecisionTreeClassifier(
        max_depth=10, random_state=42
    ),
    "KNN (k=7)": Pipeline([
        ("scaler", StandardScaler()),
        ("model", KNeighborsClassifier(n_neighbors=7)),
    ]),
    "KNN (k=21)": Pipeline([
        ("scaler", StandardScaler()),
        ("model", KNeighborsClassifier(n_neighbors=21)),
    ]),
    "MLP (32,)": Pipeline([
        ("scaler", StandardScaler()),
        ("model", MLPClassifier(hidden_layer_sizes=(32,), max_iter=500, random_state=42)),
    ]),
    "MLP (64, 32)": Pipeline([
        ("scaler", StandardScaler()),
        ("model", MLPClassifier(hidden_layer_sizes=(64, 32), max_iter=500, random_state=42)),
    ]),
}

results_rows = []
fitted_models = {}

for name, clf in models.items():
    clf.fit(X_train, y_train)
    fitted_models[name] = clf

    train_pred = clf.predict(X_train)
    test_pred = clf.predict(X_test)

    results_rows.append({
        "Model": name,
        "Train Acc": round(accuracy_score(y_train, train_pred), 4),
        "Test Acc": round(accuracy_score(y_test, test_pred), 4),
        "Test Recall (Churn=1)": round(recall_score(y_test, test_pred), 4),
    })

comparison_df = pd.DataFrame(results_rows)
# print("\n                   --- Step 6: Model Comparison Table ---\n")
# print(comparison_df.to_string(index=False))


#----------------------------------------
# Output - Step 6 - Compare more models:
#----------------------------------------

#                    --- Step 6: Model Comparison Table ---

#                       Model  Train Acc  Test Acc  Test Recall (Churn=1)
#            Baseline: LogReg     0.8065    0.8070                 0.5668
#  DecisionTree (max_depth=4)     0.7925    0.7956                 0.5134
# DecisionTree (max_depth=10)     0.8727    0.7551                 0.5187
#                   KNN (k=7)     0.8264    0.7594                 0.5160
#                  KNN (k=21)     0.8092    0.7708                 0.5535
#                   MLP (32,)     0.8399    0.7821                 0.5267
#                MLP (64, 32)     0.9475    0.7495                 0.4786

#-------------------------END of Step 6 ----------------------------------


#*********************************************************************************
#                   Step 7: Evaluate the right way
#*********************************************************************************

# Regression: R² on the test data. 
# Classification: accuracy, the confusion matrix, and recall for the class you care about. 
# Also compare with a model that always guesses the most common class: how much better are you?
# For every model, compare the training score with the test score. 
# Is any model overfitting?
#   Done when: you can say which model is best, by how much, and whether any model overfits.

# -------------------------------------------------------------------
# Detailed Model Evaluation, Confusion Matrix & Overfitting Analysis:
# -------------------------------------------------------------------
# Objectives:
# 1. Compare our top models against a Naive Baseline (DummyClassifier predicting
#    the majority class) to contextualize Accuracy vs. Recall on imbalanced data.
# 2. Evaluate the top two models (LogisticRegression and KNN k=21) using
#    Confusion Matrices, Precision, Recall, and F1-score on the test set.
# 3. Quantify and visualize overfitting (Train vs. Test Accuracy gap) across all
#    models trained in Step 6.

#-------------------------------------------
# Step 7 - Evaluate the right way  - code:
#-------------------------------------------

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# 1. Naive Baseline (Majority Class Classifier)
dummy_clf = DummyClassifier(strategy="most_frequent", random_state=42)
dummy_clf.fit(X_train, y_train)
y_pred_dummy = dummy_clf.predict(X_test)

# print("     --- Step 7: Naive Baseline vs. Top Models (Test Set) ---\n")
# print(
#     f"Naive Baseline (Always Predict 0) -> "
#     f"Accuracy: {accuracy_score(y_test, y_pred_dummy):.4f}, "
#     f"Recall (Churn=1): {recall_score(y_test, y_pred_dummy, zero_division=0):.4f}\n"
# )

# 2. Top Two Models from Step 6: Logistic Regression & KNN (k=21)
best_logreg = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LogisticRegression(max_iter=1000, random_state=42)),
])
best_logreg.fit(X_train, y_train)
y_pred_logreg = best_logreg.predict(X_test)

best_knn = Pipeline([
    ("scaler", StandardScaler()),
    ("model", KNeighborsClassifier(n_neighbors=21)),
])
best_knn.fit(X_train, y_train)
y_pred_knn = best_knn.predict(X_test)

# print("     === Classification Report: Logistic Regression (Best Overall) ===")
# print(classification_report(y_test, y_pred_logreg, digits=4))

# print("     === Classification Report: KNN (k=21) (Runner-up on Recall) ===")
# print(classification_report(y_test, y_pred_knn, digits=4))

# 3. Confusion Matrices Side-by-Side
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

ConfusionMatrixDisplay.from_predictions(
    y_test,
    y_pred_logreg,
    display_labels=["No Churn (0)", "Churn (1)"],
    cmap="Blues",
    ax=axes[0],
    colorbar=False,
)
axes[0].set_title("Confusion Matrix: Logistic Regression")

ConfusionMatrixDisplay.from_predictions(
    y_test,
    y_pred_knn,
    display_labels=["No Churn (0)", "Churn (1)"],
    cmap="Greens",
    ax=axes[1],
    colorbar=False,
)
axes[1].set_title("Confusion Matrix: KNN (k=21)")

plt.tight_layout()
plt.show()

# 4. Overfitting Analysis Summary Table (from Step 6 results)
step6_results = pd.DataFrame({
    "Model": [
        "Baseline: LogReg",
        "DecisionTree (max_depth=4)",
        "DecisionTree (max_depth=10)",
        "KNN (k=7)",
        "KNN (k=21)",
        "MLP (32,)",
        "MLP (64, 32)",
    ],
    "Train_Acc": [0.8065, 0.7925, 0.8727, 0.8264, 0.8092, 0.8399, 0.9475],
    "Test_Acc": [0.8070, 0.7956, 0.7551, 0.7594, 0.7708, 0.7821, 0.7495],
})
step6_results["Overfit_Gap (Train - Test)"] = (
    step6_results["Train_Acc"] - step6_results["Test_Acc"]
).round(4)

# print("     --- Overfitting Analysis (Train vs. Test Gap) ---")
# print(step6_results.sort_values(by="Overfit_Gap (Train - Test)", ascending=False).to_string(index=False))

#----------------------------------------
# Output - Step 7:
#----------------------------------------

#       --- Step 7: Naive Baseline vs. Top Models (Test Set) ---

# Naive Baseline (Always Predict 0) -> Accuracy: 0.7346, Recall (Churn=1): 0.0000

#       === Classification Report: Logistic Regression (Best Overall) ===
#               precision    recall  f1-score   support

#            0     0.8510    0.8937    0.8718      1035
#            1     0.6584    0.5668    0.6092       374

#     accuracy                         0.8070      1409
#    macro avg     0.7547    0.7303    0.7405      1409
# weighted avg     0.7998    0.8070    0.8021      1409

#       === Classification Report: KNN (k=21) (Runner-up on Recall) ===
#               precision    recall  f1-score   support

#            0     0.8403    0.8493    0.8448      1035
#            1     0.5702    0.5535    0.5617       374

#     accuracy                         0.7708      1409
#    macro avg     0.7053    0.7014    0.7033      1409
# weighted avg     0.7687    0.7708    0.7697      1409

#       --- Overfitting Analysis (Train vs. Test Gap) ---
#                       Model  Train_Acc  Test_Acc  Overfit_Gap (Train - Test)
#                MLP (64, 32)     0.9475    0.7495                      0.1980
# DecisionTree (max_depth=10)     0.8727    0.7551                      0.1176
#                   KNN (k=7)     0.8264    0.7594                      0.0670
#                   MLP (32,)     0.8399    0.7821                      0.0578
#                  KNN (k=21)     0.8092    0.7708                      0.0384
#            Baseline: LogReg     0.8065    0.8070                     -0.0005
#  DecisionTree (max_depth=4)     0.7925    0.7956                     -0.0031
#----------------------------End of output step 7 -------------------------------

# Explanation - Output Analysis for step 7:
#-------------------------------

# Naive Baseline (DummyClassifier — always predicting 0): 

# - Achieves 0.7346 accuracy (since ~73.5% of the test set is No Churn), 
# but 0.0000 recall for Churn = 1 — missing every customer who churns (374 actual churn cases).

# Best Model (Logistic Regression):

# - Overall Accuracy is 0.8070 (+7.24 percentage points above the naive baseline).

# - For class 1 (Churn): Precision = 0.6584, Recall = 0.5668, F1-score = 0.6092 
# — capturing roughly 56.7% of churning customers with fewer false positives than KNN (k=21) 
# (Precision = 0.5702, Recall = 0.5535, F1 = 0.5617).

# Overfitting Analysis:

# - The largest train-test gaps occur in MLP (64, 32) (0.9475 train vs. 0.7495 test, gap 0.1980) and
# DecisionTree (max_depth=10) (0.8727 vs. 0.7551, gap 0.1176), 
# showing that deeper networks and deeper trees memorize training noise.

# Logistic Regression (0.8065 vs. 0.8070, gap -0.0005) and 
# DecisionTree (max_depth=4) (0.7925 vs. 0.7956, gap -0.0031) 
# show virtually no overfitting and generalize reliably.



# Confusion Matrix Breakdown (Test Set, n = 1,409):
# - Logistic Regression: TN=925, FP=110, FN=162, TP=212
#   Catches 212 out of 374 actual churners (Recall = 0.5668) with 110 false alarms.
# - KNN (k=21): TN=879, FP=156, FN=167, TP=207
#   Catches 207 out of 374 actual churners (Recall = 0.5535) with 156 false alarms.
# Logistic Regression dominates on both fronts: fewer missed churners (162 vs. 167)
# and substantially fewer false alarms (110 vs. 156).

#-------------------------END of Step 7 --------------------




#**************************************************************************
#                   Step 8: Explain what the model learned
#***************************************************************************

# Show what drives the predictions: the coefficients next to the column names for a linear
# or logistic model, or the first questions of a decision tree (export_text). 
# Does it make sense in real life?
#   Done when: two or three sentences on which features matter most.


#--------------------------------------------------
# Step 8 - Explain what the model learned - code:
#--------------------------------------------------
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text

# Extract feature names and coefficients from the Logistic Regression model
# If using a Pipeline (e.g., best_logreg), get the "model" step (or the last step)

if "best_logreg" in globals() and hasattr(best_logreg, "named_steps"):
    clf = best_logreg.named_steps.get("model", list(best_logreg.named_steps.values())[-1])
elif "log_reg" in globals() and hasattr(log_reg, "named_steps"):
    clf = log_reg.named_steps.get("model", list(log_reg.named_steps.values())[-1])
elif "log_reg" in globals():
    clf = log_reg
else:
    raise NameError("Trained model 'best_logreg' or 'log_reg' was not found.")

if hasattr(X_train, "columns"):
    feature_names = list(X_train.columns)
else:
    feature_names = [f"feature_{i}" for i in range(X_train.shape[1])]

coefs = clf.coef_[0]

coef_df = pd.DataFrame({
    "Feature": feature_names,
    "Coefficient": coefs,
    "Abs_Impact": np.abs(coefs),
}).sort_values(by="Abs_Impact", ascending=False)


# print("--- Step 8: Top Features Driving Churn (Logistic Regression Coefficients) ---")
# print(coef_df.drop(columns=["Abs_Impact"]).to_string(index=False))

# print("\n--- Top 5 Positive (Increases Churn Risk) ---")
# print(coef_df[coef_df["Coefficient"] > 0].head(5)[["Feature", "Coefficient"]].to_string(index=False))

# print("\n--- Top 5 Negative (Decreases Churn Risk / Retention) ---")
# print(coef_df[coef_df["Coefficient"] < 0].head(5)[["Feature", "Coefficient"]].to_string(index=False))

# # Optional: First splits of a decision tree (export_text) for illustration
# dt_explain = DecisionTreeClassifier(max_depth=3, random_state=42)
# dt_explain.fit(X_train, y_train)
# print("\n--- Optional: Decision Tree (max_depth=3) Top Splits ---")
# print(export_text(dt_explain, feature_names=feature_names, max_depth=3))

#----------------------------------------
# Output - Step 8 - Explain what the model learned:
#----------------------------------------

# --- Step 8: Top Features Driving Churn (Logistic Regression Coefficients) ---
#                               Feature  Coefficient
#                                tenure    -1.236528
#                        MonthlyCharges    -0.920153
#           InternetService_Fiber optic     0.776154
#                     Contract_Two year    -0.586859
#                          TotalCharges     0.514285
#                     Contract_One year    -0.285509
#                   StreamingMovies_Yes     0.257227
#                       StreamingTV_Yes     0.257144
#                     MultipleLines_Yes     0.216167
#                  PaperlessBilling_Yes     0.182034
#        PaymentMethod_Electronic check     0.181103
#                    OnlineSecurity_Yes    -0.123561
#                        Dependents_Yes    -0.103550
#                       TechSupport_Yes    -0.100502
#  DeviceProtection_No internet service    -0.092761
#   StreamingMovies_No internet service    -0.092761
#       StreamingTV_No internet service    -0.092761
#       TechSupport_No internet service    -0.092761
#                    InternetService_No    -0.092761
#    OnlineSecurity_No internet service    -0.092761
#      OnlineBackup_No internet service    -0.092761
#                         SeniorCitizen     0.053073
#                  DeviceProtection_Yes     0.053048
#            PaymentMethod_Mailed check     0.032262
# PaymentMethod_Credit card (automatic)    -0.013039
#                      OnlineBackup_Yes    -0.012022
#                           gender_Male     0.011094
#                           Partner_Yes     0.010866
#                      PhoneService_Yes     0.006794
#        MultipleLines_No phone service    -0.006794

# --- Top 5 Positive (Increases Churn Risk) ---
#                     Feature  Coefficient
# InternetService_Fiber optic     0.776154
#                TotalCharges     0.514285
#         StreamingMovies_Yes     0.257227
#             StreamingTV_Yes     0.257144
#           MultipleLines_Yes     0.216167

# --- Top 5 Negative (Decreases Churn Risk / Retention) ---
#            Feature  Coefficient
#             tenure    -1.236528
#     MonthlyCharges    -0.920153
#  Contract_Two year    -0.586859
#  Contract_One year    -0.285509
# OnlineSecurity_Yes    -0.123561

# --- Optional: Decision Tree (max_depth=3) Top Splits ---
# |--- tenure <= 16.50
# |   |--- InternetService_Fiber optic <= 0.50
# |   |   |--- tenure <= 3.50
# |   |   |   |--- class: 0
# |   |   |--- tenure >  3.50
# |   |   |   |--- class: 0
# |   |--- InternetService_Fiber optic >  0.50
# |   |   |--- TotalCharges <= 120.00
# |   |   |   |--- class: 1
# |   |   |--- TotalCharges >  120.00
# |   |   |   |--- class: 1
# |--- tenure >  16.50
# |   |--- InternetService_Fiber optic <= 0.50
# |   |   |--- Contract_Two year <= 0.50
# |   |   |   |--- class: 0
# |   |   |--- Contract_Two year >  0.50
# |   |   |   |--- class: 0
# |   |--- InternetService_Fiber optic >  0.50
# |   |   |--- tenure <= 55.50
# |   |   |   |--- class: 0
# |   |   |--- tenure >  55.50
# |   |   |   |--- class: 0
#----------------------------End of output step 8 -------------------------------

# Explanation - Output Analysis for step 8 (What the Model Learned):
#-------------------------------------------------------------------

# Key Retention Drivers (negative coefficients): 

# tenure (-1.2365), Contract_Two year (-0.5869), 
# Contract_One year (-0.2855), and OnlineSecurity_Yes (-0.1236) 
# strongly lower churn probability — longer tenure and multi-year contracts increase customer stickiness.


# Key Churn Risk Drivers (positive coefficients): 
# 
# InternetService_Fiber optic (+0.7762), TotalCharges (+0.5143), 
# StreamingMovies_Yes (+0.2572), StreamingTV_Yes (+0.2571), and
# MultipleLines_Yes (+0.2162) increase churn risk.

# Note on MonthlyCharges (-0.9202): Because tenure, TotalCharges, and add-on services 
# (Fiber optic, StreamingTV, StreamingMovies, MultipleLines) 
# are already included as separate features, 
# the partial coefficient for MonthlyCharges in a standardized linear model can turn negative
#  due to collinearity and interaction with tenure and service bundles. 
# The shallow decision tree (max_depth=3, export_text) likewise highlights tenure 
# as the primary split alongside InternetService_Fiber optic.

#  --- Step 8: Written Takeaway (Done When 2–3 Sentences):
#----------------------------------------------------

# The model relies most heavily on customer tenure (-1.2365), contract type
# (Contract_Two year: -0.5869, Contract_One year: -0.2855), and fiber optic
# internet (InternetService_Fiber optic: +0.7762), where longer tenure and
# multi-year contracts lower churn risk while fiber optic and add-on services
# (streaming, multiple lines) associate with higher churn risk.
# 
# This makes business sense because longer contracts and tenure lock customers in, 
# whereas fiber and multi-service users often pay higher bills and compare offers more actively; 
# MonthlyCharges (-0.9202) shows a partial effect once tenure,
# TotalCharges, and service columns are jointly included in the model.

#-------------------------END of Step 8 --------------------



#**************************************************************************
#                   Step 9: Conclusion and advice
#***************************************************************************

# Answer your question. Which model do you recommend, and why? 
# Write about the limits: who is missing in the data, 
# what could be wrong in it, and 
# what could go wrong if someone used your model for real decisions?
#   Done when: a recommendation, with at least two limitations.

#--------------------------------------
# Step 9 - Conclusion and advice:
#--------------------------------------

# Recommendation:

# Logistic Regression (in a pipeline with StandardScaler) is the recommended model. 
# It achieves the highest test accuracy: 
# (0.8070, +7.24 percentage points above the 0.7346 majority-class baseline),
#   strongest Churn=1 F1-score (0.6092),
# Recall (0.5668), and Precision (0.6584), and virtually zero train-test gap(-0.0005),
#   while keeping coefficients interpretable. 
# If business policy prioritizes catching even more churners at higher outreach cost, 
#  the decision threshold can be tuned or KNN (k=21, Recall = 0.5535) reviewed.


# Limitations & Real-World Risks:

#   1. Missing information in data: No explicit cancellation reasons (relocation,
#      competitor promotions, support quality, outages, or household changes) or
#      exact churn timestamps relative to billing snapshots.

#   2. Potential data issues: Snapshot bias, class imbalance (~26.5% churn), and
#      collinearity among tenure, TotalCharges, MonthlyCharges, and service flags
#      can affect individual coefficient estimates.

#   3. Real-world decision risks: Missing 162 of 374 churners (43.3% missed) and
#      flagging 110 non-churners as false positives means blind automation could
#      waste retention budget or send offers to customers leaving for reasons
#      discounts cannot solve (such as moving away).
#-------------------------END of Step 9 --------------------




#********************************************************************************
#                         Optional: go further
#********************************************************************************


# Only when all nine requirements are done.
# • Find groups with k-means (scale first). 
# Describe each group in words, and compare y between the groups.

# • Use validation data (60 / 20 / 20) to choose the best model and setting, and look at the test data
# only once, at the end.

# Good to know. A higher score is not the goal. A clear question, honest cleaning, a fair comparison
# and a well-argued recommendation count for more than the best number. A model that looks too good
# to be true usually is: find out why.


# 1. K-Means clustering (with scaling first), cluster descriptions, and
#    comparison of target y (churn rate) across clusters.

# 2. Strict 60 / 20 / 20 split (Train / Validation / Test): select the best  model & 
#    hyperparameter setting on Validation, and evaluate on Test only once at the very end.
#----------------------------------------------------------------------------------------
# Code:

# import numpy as np
# import pandas as pd
# from sklearn.cluster import KMeans
# from sklearn.linear_model import LogisticRegression
# from sklearn.metrics import accuracy_score, classification_report, f1_score, recall_score
# from sklearn.model_selection import train_test_split
# from sklearn.neighbors import KNeighborsClassifier
# from sklearn.pipeline import Pipeline
# from sklearn.preprocessing import StandardScaler
# from sklearn.tree import DecisionTreeClassifier

# # --- Part A: K-Means Clustering (Scale First) ---
# # Select numeric features for clustering (adjust list if needed based on df columns)

# numeric_cols = [c for c in ["tenure", "MonthlyCharges", "TotalCharges"] if c in df.columns]
# if not numeric_cols:
#     numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

# # Ensure numeric values and drop rows with missing values in selected columns
# cluster_data = df[numeric_cols].apply(pd.to_numeric, errors="coerce")
# valid_idx = cluster_data.dropna().index
# X_cluster = cluster_data.loc[valid_idx]
# y_cluster = y.loc[valid_idx] if hasattr(y, "loc") else pd.Series(y)[valid_idx]

# scaler_km = StandardScaler()
# X_scaled_km = scaler_km.fit_transform(X_cluster)

# kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
# clusters = kmeans.fit_predict(X_scaled_km)

# cluster_summary = X_cluster.copy()
# cluster_summary["Cluster"] = clusters
# cluster_summary["Churn_rate (y=1)"] = y_cluster.values

# print("\n--- Optional A: K-Means Cluster Profiles & Churn Rate ---")
# grouped_means = cluster_summary.groupby("Cluster").mean(numeric_only=True)
# grouped_counts = cluster_summary["Cluster"].value_counts().sort_index()
# print("Cluster sizes:\n", grouped_counts.to_string())
# print("\nMean feature values and churn rate per cluster:\n", grouped_means.round(4).to_string())



# # --- Part B: Strict 60 / 20 / 20 Split (Train / Validation / Test) ---
# # Prepare feature matrix X from df (excluding target if present)
# #----------------------------------------------------------------

# X_full = df.drop(columns=["Churn"], errors="ignore").copy()

# # Convert object/boolean columns if not already numeric

# X_full = pd.get_dummies(X_full, drop_first=True)
# X_full = X_full.apply(pd.to_numeric, errors="coerce").fillna(0)

# # First split: 80% (Train+Val) and 20% (Test - held out until the end)
# X_trainval, X_test_final, y_trainval, y_test_final = train_test_split(
#     X_full, y, test_size=0.20, random_state=42, stratify=y
# )

# # Second split: from the 80%, 75% goes to Train (0.80 * 0.75 = 60%)
# # and 25% goes to Validation (0.80 * 0.25 = 20%)

# X_train_60, X_val_20, y_train_60, y_val_20 = train_test_split(
#     X_trainval, y_trainval, test_size=0.25, random_state=42, stratify=y_trainval
# )

# print(
#     f"\n--- Optional B: Split Sizes -> Train: {len(X_train_60)} "
#     f"({len(X_train_60)/len(X_full):.1%}), "
#     f"Val: {len(X_val_20)} ({len(X_val_20)/len(X_full):.1%}), "
#     f"Test: {len(X_test_final)} ({len(X_test_final)/len(X_full):.1%}) ---"
# )

# # Candidate models tuned/selected on VALIDATION set only

# candidates = {
#     "LogReg (C=0.1)": Pipeline([
#         ("scaler", StandardScaler()),
#         ("model", LogisticRegression(C=0.1, max_iter=1000, random_state=42)),
#     ]),
#     "LogReg (C=1.0)": Pipeline([
#         ("scaler", StandardScaler()),
#         ("model", LogisticRegression(C=1.0, max_iter=1000, random_state=42)),
#     ]),
#     "DecisionTree (max_depth=4)": DecisionTreeClassifier(max_depth=4, random_state=42),
#     "DecisionTree (max_depth=8)": DecisionTreeClassifier(max_depth=8, random_state=42),
#     "KNN (k=21)": Pipeline([
#         ("scaler", StandardScaler()),
#         ("model", KNeighborsClassifier(n_neighbors=21)),
#     ]),
# }

# val_rows = []
# for name, pipe in candidates.items():
#     pipe.fit(X_train_60, y_train_60)
#     val_pred = pipe.predict(X_val_20)
#     val_rows.append({
#         "Model": name,
#         "Val_Acc": round(accuracy_score(y_val_20, val_pred), 4),
#         "Val_Recall": round(recall_score(y_val_20, val_pred, zero_division=0), 4),
#         "Val_F1": round(f1_score(y_val_20, val_pred, zero_division=0), 4),
#     })

# val_df = pd.DataFrame(val_rows).sort_values(by="Val_F1", ascending=False)
# print("\n--- Validation Results (Selection Done Here) ---")
# print(val_df.to_string(index=False))

# # Select best model based on Validation F1 (or Acc/Recall per goal)

# best_name = val_df.iloc[0]["Model"]
# best_pipe = candidates[best_name]

# # Fit best model on Train (60%) — or Train+Val (80%) after choosing setting on Val —
# # and evaluate on TEST (20%) ONLY ONCE at the very end

# best_pipe.fit(X_train_60, y_train_60)
# test_pred_final = best_pipe.predict(X_test_final)

# print(f"\n--- Final Single Evaluation on Held-Out Test Set ({best_name}) ---")
# print(f"Test Accuracy: {accuracy_score(y_test_final, test_pred_final):.4f}")
# print(f"Test Recall (Churn=1): {recall_score(y_test_final, test_pred_final, zero_division=0):.4f}")
# print(f"Test F1 (Churn=1): {f1_score(y_test_final, test_pred_final, zero_division=0):.4f}")
# print(classification_report(y_test_final, test_pred_final, digits=4))
#------------------------------------------------------------------------


# Comment of Figure: GoFurther_10.Confusion_matrix.png
#------------------------------------------------------


# --- Optional A: K-Means Cluster Descriptions & Churn (y) Comparison ---

# - Cluster 0 (n=2,151; tenure ~29.62 mo, MonthlyCharges ~26.63, TotalCharges ~815.26):
#   Lower-cost, mid-tenure customers with the lowest churn rate (0.1232 / 12.32%).
# - Cluster 1 (n=2,197; tenure ~58.57 mo, MonthlyCharges ~89.74, TotalCharges ~5,249.43):
#   Long-tenured customers with high monthly and total charges and low churn
#   (0.1538 / 15.38%).
# - Cluster 2 (n=2,684; tenure ~13.26 mo, MonthlyCharges ~74.97, TotalCharges ~1,031.88):
#   Shorter-tenure customers with relatively high monthly bills and by far the
#   highest churn rate (0.4717 / 47.17%) — about 3.8x Cluster 0 and 3.1x Cluster 1.

# --- Optional A: K-Means Cluster Profiles & Churn Rate ---
# Cluster sizes:
#  Cluster
# 0    2151
# 1    2197
# 2    2684

# Mean feature values and churn rate per cluster:
#            tenure  MonthlyCharges  TotalCharges  Churn_rate (y=1)
# Cluster                                                         
# 0        29.6206         26.6322      815.2556            0.1232
# 1        58.5703         89.7437     5249.4270            0.1538
# 2        13.2627         74.9658     1031.8788            0.4717

#------------------------ End of Part A with output-----------------------------



# --- Optional B: 60 / 20 / 20 Validation Selection & Single Test Evaluation ---

# - Selected on Validation F1: DecisionTree (max_depth=8) achieved the highest
#   Validation F1 (0.4960, Val Recall = 0.4118, Val Acc = 0.7779) among candidates.

# - Evaluated once on the held-out Test set (n=1,409): DecisionTree (max_depth=8)
#   reached Test Accuracy = 0.7729, Churn=1 Precision = 0.5985, Recall = 0.4385,
#   and F1 = 0.5062, consistent with its validation performance.
#

# --- Optional B: Split Sizes -> Train: 4225 (60.0%), Val: 1409 (20.0%), Test: 1409 (20.0%) ---

# --- Validation Results (Selection Done Here) ---
#                      Model  Val_Acc  Val_Recall  Val_F1
# DecisionTree (max_depth=8)   0.7779      0.4118  0.4960
# DecisionTree (max_depth=4)   0.7885      0.3342  0.4562
#             LogReg (C=1.0)   0.7502      0.1096  0.1889
#             LogReg (C=0.1)   0.7509      0.1016  0.1780
#                 KNN (k=21)   0.7346      0.0000  0.0000

# --- Final Single Evaluation on Held-Out Test Set (DecisionTree (max_depth=8)) ---
# Test Accuracy: 0.7729
# Test Recall (Churn=1): 0.4385
# Test F1 (Churn=1): 0.5062
#               precision    recall  f1-score   support

#            0     0.8150    0.8937    0.8525      1035
#            1     0.5985    0.4385    0.5062       374

#     accuracy                         0.7729      1409
#    macro avg     0.7068    0.6661    0.6794      1409
# weighted avg     0.7575    0.7729    0.7606      1409

#------------------------ End of Part B with output -----------------------



#**************************************************************************
#               Optional: go further - Overview
#**************************************************************************

# - K-Means (after StandardScaler on tenure, MonthlyCharges, TotalCharges):

#   * Cluster 0 (n=2,151; tenure ~29.62 mo, MonthlyCharges ~26.63, TotalCharges ~815.26):
#     Lower-cost, mid-tenure customers with the lowest churn rate (0.1232 / 12.32%).

#   * Cluster 1 (n=2,197; tenure ~58.57 mo, MonthlyCharges ~89.74, TotalCharges ~5,249.43):
#     Long-tenured, higher-spend loyal customers with low churn (0.1538 / 15.38%).

#   * Cluster 2 (n=2,684; tenure ~13.26 mo, MonthlyCharges ~74.97, TotalCharges ~1,031.88):
#     Shorter-tenure customers with relatively high monthly bills and by far the
#     highest churn rate (0.4717 / 47.17%).

# - Strict 60 / 20 / 20 split (Train: 4,225, Val: 1,409, Test: 1,409):

#   * Model selection on Validation F1 chose DecisionTree (max_depth=8)
#     (Val F1 = 0.4960, Val Recall = 0.4118, Val Acc = 0.7779).

#   * Single final evaluation on the held-out Test set gave Test Accuracy = 0.7729,
#     Churn=1 Precision = 0.5985, Recall = 0.4385, and F1 = 0.5062.


#-------------------------END of Optional: go further --------------------