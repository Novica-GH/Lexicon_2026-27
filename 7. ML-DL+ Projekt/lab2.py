from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
DATA = Path(__file__).parent
apartments = pd.read_csv(DATA / "apartments.csv")
churn = pd.read_csv(DATA / "churn.csv")



# Exercise 1:

# Prepare the apartments. y is price_kr. X is all the other columns. district is text, so turn it into
# numbers with pd.get_dummies(..., dtype=int). Print X.columns.
#   Expected: district becomes five columns: district_Centrum, district_Eriksberg ... with 0 or 1.

y = apartments["price_kr"]
X = pd.get_dummies(apartments.drop(columns=["price_kr"]), columns=["district"], dtype=int)

# print(X.columns)

# Output Exercise 1:
#---------------------

# Index(['area_m2', 'rooms', 'floor', 'year_built', 'distance_center_km', 'balcony', 'monthly_fee_kr', 
#        'district_Centrum', 
#        'district_Eriksberg', 
#        'district_Gottsunda', 
#        'district_Luthagen',
#        'district_Sävja'],
#       dtype='str')
#---------------------------------


# Exercise 2 :

# Split into training and test data: 
# test_size=0.2, random_state=42. 
# Print how many rows each part has.
#   Expected: 320 and 80.

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# print("Train rows:", len(X_train))
# print("Test rows:", len(X_test))

# Output Exercise 2:
#-------------------
# Train rows: 320
# Test rows: 80
#------------------------------------


# Exercise 3:

# Train a LinearRegression on the training data. 
# Print the R² score on the test data with model.score(X_test, y_test).
#   Expected: About 0.932.

from sklearn.linear_model import LinearRegression

model = LinearRegression()
model.fit(X_train, y_train)

# print("R^2 test score:", model.score(X_test, y_test))

# Output Exercise 3: 
#-------------------
# R^2 test score: 0.9319717836355159
#-----------------------------------


# Exercise 4:

# Print each coefficient next to its column name: pd.Series(reg.coef_, index=X.columns). 
# How much does a balcony add? 
# How much does one extra km from the centre cost?
#   Expected: Balcony about +146 000 kr, every km from the centre about -109 000 kr. 
#             rooms is negative: with the same area, more rooms means smaller rooms.

reg = model
coefs = pd.Series(reg.coef_, index=X.columns)
# print(coefs)

# Output Exercise 4: 
#-------------------

# area_m2                47532.119324
# rooms                 -59924.257050
# floor                  10545.018473
# year_built              3624.587986
# distance_center_km   -108986.806596
# balcony               146376.342558
# monthly_fee_kr           -84.717926
# district_Centrum       49006.839129
# district_Eriksberg     22164.369734
# district_Gottsunda    -50654.910101
# district_Luthagen     -35993.559723
# district_Sävja         15477.260961
# dtype: float64
#------------------------------------


# Exercise 5:

# Predict the price of a new apartment: 65 m², 3 rooms, floor 2, built 1995, in Luthagen, 
# 1.8 km from the centre, with balcony, fee 3500 kr. 
#   Tip: build a one-row DataFrame with exactly the same columns as X.
#   Expected: About 3 297 000 kr.

new_apt = pd.DataFrame(0, index=[0], columns=X.columns)

new_apt["area_m2"] = 65
new_apt["rooms"] = 3
new_apt["floor"] = 2
new_apt["year_built"] = 1995
new_apt["distance_center_km"] = 1.8
new_apt["balcony"] = 1
new_apt["monthly_fee_kr"] = 3500
new_apt["district_Luthagen"] = 1

pred_price = reg.predict(new_apt)[0]
# print("Predicted price (kr):", round(pred_price))

# Output Exercise 5: 
#-------------------
# Predicted price (kr): 3296615
#---------------------------------


# Exercise 6:

# Now the webshop. How many customers churned (left) and how many stayed? 
# Use value_counts() on churned.
#   Expected: 834 stayed (0), 166 churned (1).

# print(churn["churned"].value_counts())

# Output Exercise 6: 
#-------------------
# churned
# 0    834
# 1    166
# Name: count, dtype: int64
#--------------------------


# Exercise 7:

# Classification: 
# X is all columns except customer_id and churned, 
# y is churned. 
# Split with test_size=0.2, random_state=42 and stratify=y. 
# Train a LogisticRegression(max_iter=1000) and  print the accuracy on the test data.
#   Expected: About 0.86.

from sklearn.linear_model import LogisticRegression

X_churn = churn.drop(columns=["customer_id", "churned"])
y_churn = churn["churned"]

X_c_train, X_c_test, y_c_train, y_c_test = train_test_split(
    X_churn, y_churn, test_size=0.2, random_state=42, stratify=y_churn
)

clf = LogisticRegression(max_iter=1000)
clf.fit(X_c_train, y_c_train)

# print("Test accuracy:", clf.score(X_c_test, y_c_test))

# Output Exercise 7: 
#-------------------
# Test accuracy: 0.86
#--------------------


# Exercise 8:

# Print predict_proba for the first 5 test customers next to the prediction. 
# What do the two numbers in each row mean?
#   Expected: Each row: [probability of staying, probability of churning]. 
#             The prediction is 1 when the second number is above 0.5.

probs = clf.predict_proba(X_c_test[:5])
preds = clf.predict(X_c_test[:5])

# for i, (p, pred) in enumerate(zip(probs, preds)):
#     print(f"Customer {i}: probs={p.round(4)} -> pred={pred}")


# Output Exercise 8:
# ------------------
# Customer 0: probs=[0.9622 0.0378] -> pred=0
# Customer 1: probs=[0.979 0.021] -> pred=0
# Customer 2: probs=[0.6983 0.3017] -> pred=0
# Customer 3: probs=[0.9634 0.0366] -> pred=0
# Customer 4: probs=[0.6738 0.3262] -> pred=0

# Each row in predict_proba has two numbers: [probability of staying (0), probability of churning (1)].
# The model predicts class 1 (churned) when the second probability is greater than 0.5 (with default threshold 0.5).
#-------------------------------------------------------------------------------------------------------------------


# Exercise 9:

# Train a DecisionTreeClassifier(max_depth=3, random_state=42) on the same data. 
# Compare its accuracy with the logistic regression.
#   Expected: About 0.855: almost the same as the logistic regression.

from sklearn.tree import DecisionTreeClassifier

tree = DecisionTreeClassifier(max_depth=3, random_state=42)
tree.fit(X_c_train, y_c_train)

logreg_acc = clf.score(X_c_test, y_c_test)
tree_acc = tree.score(X_c_test, y_c_test)

# print(f"LogisticRegression test accuracy: {logreg_acc:.4f}")
# print(f"DecisionTreeClassifier test accuracy: {tree_acc:.4f}")
# print(f"Difference (tree - logreg): {tree_acc - logreg_acc:+.4f}")

# Output Exercise 9:
# ------------------
# LogisticRegression test accuracy: 0.8600
# DecisionTreeClassifier test accuracy: 0.8550
# Difference (tree - logreg): -0.0050

# DecisionTreeClassifier (max_depth=3) achieves around 0.855 accuracy on the test set,
# which is almost the same as LogisticRegression (~0.86).
#--------------------------------------------------------------------------------------


# Exercise 10:

# Print the tree as text with export_text(tree, feature_names=list(Xc.columns)). 
# Which feature does the tree ask about first? 
# Does that make sense for a webshop?
#   Expected: The first question is days_since_last_order <= 185.5.

from sklearn.tree import export_text

# print(export_text(tree, feature_names=list(X_churn.columns)))

# Output Exercise 10:
# ------------------

# |--- days_since_last_order <= 185.50
# |   |--- orders_last_year <= 4.50
# |   |   |--- days_since_last_order <= 78.00
# |   |   |   |--- class: 0
# |   |   |--- days_since_last_order >  78.00
# |   |   |   |--- class: 1
# |   |--- orders_last_year >  4.50
# |   |   |--- days_since_last_order <= 97.50
# |   |   |   |--- class: 0
# |   |   |--- days_since_last_order >  97.50
# |   |   |   |--- class: 0
# |--- days_since_last_order >  185.50
# |   |--- days_since_last_order <= 245.00
# |   |   |--- days_since_last_order <= 204.00
# |   |   |   |--- class: 1
# |   |   |--- days_since_last_order >  204.00
# |   |   |   |--- class: 0
# |   |--- days_since_last_order >  245.00
# |   |   |--- class: 1


# First split feature: days_since_last_order <= 185.5.
# Yes, this makes sense for a webshop: customers who have not ordered
# for over 6 months (185.5 days) are much more likely to have churned than recent buyers.
#----------------------------------------------------------------------------------------

# Exercise 11:

# Unsupervised: use KMeans(n_clusters=3, n_init=10, random_state=42) to find 3 groups of customers, 
# using only orders_last_year and avg_order_value. 
# Scale them first with StandardScaler.
# Add the group as a new column and print the average of each group with groupby. 
# Describe the three groups in words.
#   Expected: Three groups of 527, 291 and 182 customers: 
#             few orders, many orders, and big orders (about 960 kr each). 
#             The few-orders group churns most. 
#             Your group numbers may come in a different order.

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

cluster_features = churn[["orders_last_year", "avg_order_value"]]

scaler = StandardScaler()
X_scaled = scaler.fit_transform(cluster_features)

kmeans = KMeans(n_clusters=3, n_init=10, random_state=42)
churn["cluster"] = kmeans.fit_predict(X_scaled)

# print(churn["cluster"].value_counts())
# print(churn.groupby("cluster")[["orders_last_year", "avg_order_value", "churned"]].mean())

# Output Exercise 11:
# ------------------

# cluster
# 0    527
# 1    291
# 2    182
# Name: count, dtype: int64
#          orders_last_year  avg_order_value   churned
# cluster                                             
# 0                5.633776       456.333966  0.210626
# 1               11.079038       460.463918  0.096220
# 2                7.763736       960.219780  0.148352

# Cluster descriptions (cluster IDs 0/1/2 may appear in any order):
# - Few-orders group: low orders_last_year and moderate/typical order size; has the highest churn rate.
# - Many-orders group: highest orders_last_year with moderate avg_order_value; loyal, frequent buyers.
# - Big-orders group: high avg_order_value (around 960 kr) with fewer orders than frequent buyers.
#-------------------------------------------------------------------------------------------------------

# Exercise 12 (challenge):

# Try KNeighborsClassifier with n_neighbors 1, 5 and 15 on the churn data. 
# Print the accuracy for each. 
# Which k is best?
#   Expected: k=1: 0.745, k=5: 0.83, k=15: 0.83.

from sklearn.neighbors import KNeighborsClassifier

for k in [1, 5, 15]:
    knn = KNeighborsClassifier(n_neighbors=k)
    knn.fit(X_c_train, y_c_train)
    acc = knn.score(X_c_test, y_c_test)
    print(f"k={k}: test accuracy = {acc:.4f}")

# Output Exercise 12:
# ------------------
# k=1: test accuracy = 0.7450
# k=5: test accuracy = 0.8300
# k=15: test accuracy = 0.8300

# Best k: k=5 and k=15 tie at ~0.83 test accuracy (significantly better than k=1 at ~0.745).
# k=1 overfits to noise in individual training points; 
# k=5 or k=15 smooths out local noise.
#-------------------------------------------------------------------------------------------