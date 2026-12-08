# Project ML-DL: Predict with machine learning - Telco Customer Churn Prediction
# Period: December 7–18, 2026
# Dataset: telco_churn.csv (Telco Customer Churn)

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


#****************************
# Step 1: Understand the task
#*****************************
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



#************************
# Step 2: Clean the data 
#************************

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




#****************************
# Step 3: Explore with charts
#*****************************

# Make at least three charts that help answer your question, for example how y is spread,
# and how y differs between groups or changes with a feature. 
# Every chart has axis labels and a title, and a sentence under it about what it shows.
#   Done when: three charts, each with a written takeaway.

#--------------------------------------
# Step 3 - Explore with charts  - code.py:
#--------------------------------------

import matplotlib.pyplot as plt

# ------------------------------------------------------------------------------
# Chart 1: Distribution of target variable (Churn)
# Shows how many customers stayed ("No") vs. left ("Yes").
# ------------------------------------------------------------------------------
churn_counts = df_clean["Churn"].value_counts()

fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(churn_counts.index, churn_counts.values)
ax.set_title("Customer Churn Distribution")
ax.set_xlabel("Churn")
ax.set_ylabel("Number of Customers")
plt.tight_layout()
plt.show()

# Takeaway sentence (what Chart 1 shows):
takeaway_1 = (
    "Most customers stay ('No'), while a smaller but substantial share leave ('Yes'), "
    "so the target classes are imbalanced."
)
print("Chart 1 takeaway:", takeaway_1)


# ------------------------------------------------------------------------------
# Chart 2: Churn rate across contract types (Contract)
# Compares percentage of churned customers between month-to-month, one-year,
# and two-year contracts.
# ------------------------------------------------------------------------------
churn_rate_contract = (
    df_clean.assign(churn_flag=(df_clean["Churn"] == "Yes").astype(int))
    .groupby("Contract")["churn_flag"]
    .mean()
    * 100
)

fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(churn_rate_contract.index, churn_rate_contract.values)
ax.set_title("Churn Rate by Contract Type")
ax.set_xlabel("Contract Type")
ax.set_ylabel("Churn Rate (%)")
plt.tight_layout()
plt.show()

# Takeaway sentence (what Chart 2 shows):
takeaway_2 = (
    "Customers with month-to-month contracts churn at a much higher rate than "
    "customers on one-year or two-year contracts."
)
print("Chart 2 takeaway:", takeaway_2)


# ------------------------------------------------------------------------------
# Chart 3: Tenure distribution by Churn status
# Compares how long customers who stayed vs. left have been with the company.
# ------------------------------------------------------------------------------
stay_tenure = df_clean.loc[df_clean["Churn"] == "No", "tenure"]
leave_tenure = df_clean.loc[df_clean["Churn"] == "Yes", "tenure"]

fig, ax = plt.subplots(figsize=(6, 4))
ax.boxplot([stay_tenure, leave_tenure], tick_labels=["No (Stayed)", "Yes (Churned)"])
ax.set_title("Tenure by Churn Status")
ax.set_xlabel("Churn")
ax.set_ylabel("Tenure (Months)")
plt.tight_layout()
plt.show()

# Takeaway sentence (what Chart 3 shows):
takeaway_3 = (
    "Customers who churn typically have much shorter tenure than those who stay, "
    "showing higher early-stage churn risk."
)
print("Chart 3 takeaway:", takeaway_3)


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



#*************************************
# Step 4: Prepare the data for a model
#*************************************

# Choose X and y. Turn text columns into numbers with one-hot encoding. 
# Split into training and test data (20 % test, random_state=42, and stratify=y for classification).
# For every feature, ask: would we know this before we know the answer? 
# A column that is calculated from y, or only known afterwards, does not belong in X.
#   Done when: X contains only numbers, and you can defend every column in it.


#--------------------------------------
# Step 4 - ...  - code:
#--------------------------------------



#----------------------------------------
# Output - Step 4 - ...:
#----------------------------------------

#-------------------------END of Step 4 --------------------

#****************************
# Step 5: 
#*****************************

#--------------------------------------
# Step 5 - ...  - code:
#--------------------------------------



#----------------------------------------
# Output - Step 5 - ...:
#----------------------------------------

#-------------------------END of Step 5 --------------------

#****************************
# Step 6: 
#*****************************

#--------------------------------------
# Step 6 - ...  - code:
#--------------------------------------



#----------------------------------------
# Output - Step 6 - ...:
#----------------------------------------

#-------------------------END of Step 6 --------------------


#****************************
# Step 7: 
#*****************************


#--------------------------------------
# Step 7 - ...  - code:
#--------------------------------------



#----------------------------------------
# Output - Step 7 - ...:
#----------------------------------------

#-------------------------END of Step 7 --------------------




#****************************
# Step 8: 
#*****************************


#--------------------------------------
# Step 8 - ...  - code:
#--------------------------------------



#----------------------------------------
# Output - Step 8 - ...:
#----------------------------------------

#-------------------------END of Step 8 --------------------




#****************************
# Step 9: 
#*****************************


#--------------------------------------
# Step 9 - ...  - code:
#--------------------------------------



#----------------------------------------
# Output - Step 9 - ...:
#----------------------------------------

#-------------------------END of Step 9 --------------------



#***************************    *
#  Optional: go further
#*****************************