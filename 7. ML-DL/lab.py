from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import sklearn

DATA = Path(__file__).parent  # the folder this .py file is in
df = pd.read_csv(DATA / "apartments.csv")


# Exercise 1 - Check library versions

# Set up: install the libraries in the terminal with pip install scikit-learn pandas matplotlib (on Mac:
#pip3). Then create a file lab.py in the same folder as the CSV files, paste the header above, and
#print the versions with sklearn.__version__ and pd.__version__.
#Expected: Two version numbers, no errors. If you get FileNotFoundError, the .py file is not in the
#same folder as apartments.csv.
#-------------------------------

# print("scikit-learn version:", sklearn.__version__)
# print("pandas version:", pd.__version__)

# Output Exercise 1:
#---------------------

# scikit-learn version: 1.9.1
# pandas version: 3.1.1
#-----------------------------


# Exercise 2

# Print the first 5 rows of the apartments with df.head(), and the number of rows and columns with
# df.shape.
# Expected: 400 rows and 9 columns.
#----------------------------------

# print("\nFirst 5 rows:")
# print(df.head())
# print("\nShape (rows, columns):", df.shape)

# Output Exercise 2:
#-------------------

# First 5 rows:
#    area_m2  rooms  floor  year_built   district  distance_center_km  balcony  monthly_fee_kr  price_kr
# 0       22      1      7        1973  Gottsunda                 5.0        1            1470   1160000
# 1       60      2      8        1970      Sävja                10.7        1            4080   1780000
# 2       35      1      4        1947  Gottsunda                 4.5        0            1900   1270000
# 3       54      2      2        1996   Luthagen                 1.8        0            3610   2710000
# 4       76      3      1        1963   Luthagen                 1.1        0            4140   3610000

# Shape (rows, columns): (400, 9)
#----------------------------------

# Exercise 3

# Use df.describe() to find the cheapest, the most expensive and the average price.
# Expected: Cheapest 450 000 kr, most expensive 5 460 000 kr, average about 3 061 000 kr.
#----------------------------

# print("\nDescribe table:")
# print(df.describe())

# cheapest = df["price_kr"].min()
# most_expensive = df["price_kr"].max()
# average_price = df["price_kr"].mean()

# print(f"\nCheapest price: {cheapest:,.0f} kr")
# print(f"Most expensive price: {most_expensive:,.0f} kr")
# print(f"Average price: {average_price:,.0f} kr")

# Output Exercise 3: 
#-------------------

# Describe table:
#           area_m2       rooms      floor   year_built  distance_center_km     balcony  monthly_fee_kr      price_kr
# count  400.000000  400.000000  400.00000   400.000000          400.000000  400.000000      400.000000  4.000000e+02
# mean    67.240000    2.752500    4.12250  1973.555000            3.966750    0.560000     3888.350000  3.061000e+06
# std     21.390565    1.088211    2.50363    28.713204            2.946715    0.497009     1355.156412  9.288479e+05
# min     22.000000    1.000000    0.00000  1925.000000            0.300000    0.000000     1180.000000  4.500000e+05
# 25%     52.000000    2.000000    2.00000  1949.750000            1.475000    0.000000     3010.000000  2.387500e+06
# 50%     67.000000    3.000000    4.00000  1970.500000            3.000000    1.000000     3795.000000  3.100000e+06
# 75%     82.000000    3.000000    6.00000  1998.000000            6.200000    1.000000     4690.000000  3.650000e+06
# max    125.000000    6.000000    8.00000  2024.000000           10.800000    1.000000     8440.000000  5.460000e+06

# Cheapest price: 450,000 kr
# Most expensive price: 5,460,000 kr
# Average price: 3,061,000 kr
#----------------------------


# Exercise 4

# Which district has the highest average price? 
# Use groupby and sort the result.
# Expected: Centrum, about 3 410 000 kr. Sävja is the cheapest.
#--------------------------------------------------------------

# avg_price_by_district = (
#     df.groupby("district")["price_kr"]
#     .mean()
#     .sort_values(ascending=False)
# )

# print("\nAverage price by district (descending):")
# print(avg_price_by_district.round(0))

# highest_district = avg_price_by_district.index[0]
# highest_avg = avg_price_by_district.iloc[0]
# cheapest_district = avg_price_by_district.index[-1]
# cheapest_avg = avg_price_by_district.iloc[-1]

# print(f"\nHighest average price: {highest_district} ({highest_avg:,.0f} kr)")
# print(f"Cheapest average price: {cheapest_district} ({cheapest_avg:,.0f} kr)")

# Output Exercise 4: 
#-------------------

# Average price by district (descending):
# district
# Centrum      3409885.0
# Luthagen     3227333.0
# Eriksberg    3163194.0
# Gottsunda    2800741.0
# Sävja        2718588.0
# Name: price_kr, dtype: float64

# Highest average price: Centrum (3,409,885 kr)
# Cheapest average price: Sävja (2,718,588 kr)
#---------------------------------------------


# Exercise 5 · written answer

# We want to predict price_kr. Which column is the label (y)? 
# Name three columns you would use as
# features (X). Is this regression or classification? Why?
#---------------------------------------------------------

# Exercise 5 (written answer):
# 1. Label (y): The column "price_kr", because it is the target variable we want the model to predict.
# 2. Three features (X): For example "district", "monthly_fee_kr", "year_built".
# 3. Regression vs. Classification: 
#    This is a regression problem because the target variable ("price_kr") is a continuous 
#    numerical value rather than a discrete category or class label.
#-------------------------------------------------------------------


# Exercise 6 · written answer

# For each case, say if it's supervised or unsupervised, and if supervised, regression or
# classification.

# a) Guess tomorrow's temperature
# b) Sort emails into spam / not spam
# c) Find groups of similar customers, without any labels
# d) Guess how many minutes a delivery will take
# e) Decide if a photo shows a cat or a dog
# f) Find unusual bank transactions without knowing which ones are fraud
#-----------------------------------------------------------------------

# Exercise 6 (written answer):

# a) Guess tomorrow's temperature: Supervised — regression (continuous numerical value).
# b) Sort emails into spam / not spam: Supervised — classification (two discrete classes).
# c) Find groups of similar customers, without any labels: Unsupervised (clustering with no target labels).
# d) Guess how many minutes a delivery will take: Supervised — regression (continuous numerical duration).
# e) Decide if a photo shows a cat or a dog: Supervised — classification (discrete categories/classes).
# f) Find unusual bank transactions without knowing which ones are fraud: 
#    Unsupervised (anomaly/outlier detection without labeled fraud examples).
#----------------------------------------------------------------------------

# Exercise 7:

# Make a scatter plot with area_m2 on the x-axis and price_kr on the y-axis. 
# Add axis labels and a title. 
# What pattern do you see?
# Expected: A cloud of points going up to the right: bigger apartments cost more, but with a lot of spread.
#---------------------------------------------------

# plt.figure(figsize=(8, 5))
# plt.scatter(df["area_m2"], df["price_kr"], alpha=0.6)
# plt.xlabel("Area (m²)")
# plt.ylabel("Price (kr)")
# plt.title("Apartment Price vs. Area")
# plt.tight_layout()
# plt.show()

# Written observation (What pattern do you see?):
# There is a cloud of points trending upward to the right: 
#  - bigger apartments generally cost more, but there is considerable spread.
#-----------------------------------------------------------------------------

# Exercise 8 -  Your first model. 

# Train a LinearRegression with only area_m2 as the feature. 
# Print model.coef_ and model.intercept_. 
# What does the coefficient mean in kronor?
# Expected: coef_ is about 38 172: every extra m² adds about 38 000 kr. intercept_ is about 494 000.
#----------------------------------------------------------

# from sklearn.linear_model import LinearRegression

# X_area = df[["area_m2"]]
# y = df["price_kr"]

# model_area = LinearRegression()
# model_area.fit(X_area, y)

# print(f"\nExercise 8 — coef_: {model_area.coef_[0]:,.2f}")
# print(f"Exercise 8 — intercept_: {model_area.intercept_:,.2f}")


# Output Exercise 8:
#------------------
# Exercise 8 — coef_: 38,172.08
# Exercise 8 — intercept_: 494,309.44


# Written answer (What does the coefficient mean in kronor?):
#------------------------------------------------------------
# The coefficient (coef_ ≈ 38,172) means that each additional square meter (1 m²)
# increases the predicted apartment price by about 38,172 kr on average.
# (The intercept ≈ 494,000 kr is the baseline price at 0 m².)
#---------------------------------------------


# Exercise 9:

# Use the model to predict the price of a 70 m² apartment.
# Expected: About 3 166 000 kr.

# from sklearn.linear_model import LinearRegression

# X_area = df[["area_m2"]]
# y = df["price_kr"]

# model_area = LinearRegression()
# model_area.fit(X_area, y)

# new_apartment = pd.DataFrame({"area_m2": [70]})
# predicted_price = model_area.predict(new_apartment)[0]

# print(f"\nExercise 9 — Predicted price for 70 m²: {predicted_price:,.0f} kr")

# Output Exercise 9:
#------------------
# Exercise 9 — Predicted price for 70 m²: 3,166,355 kr
#------------------------------------------------------


# Exercise 10:

# Predict the price of three apartments in one call: 30, 70 and 120 m². 
# Does the difference between them match the coefficient?

# Expected: About 1 639 000, 3 166 000 and 5 075 000 kr. 
#           50 m² more = about 1.9 million more (50 × 38 000).
#-------------------------------------------------------------

# from sklearn.linear_model import LinearRegression

# X_area = df[["area_m2"]]
# y = df["price_kr"]

# model_area = LinearRegression()
# model_area.fit(X_area, y)

# apartments_to_predict = pd.DataFrame({"area_m2": [30, 70, 120]})
# predicted_prices = model_area.predict(apartments_to_predict)

# print("\nExercise 10 — Predicted prices:")
# for area, price in zip(apartments_to_predict["area_m2"], predicted_prices):
#     print(f"  {area} m²: {price:,.0f} kr")

# diff_30_to_70 = predicted_prices[1] - predicted_prices[0]
# diff_70_to_120 = predicted_prices[2] - predicted_prices[1]
# expected_diff_70_to_120 = 50 * model_area.coef_[0]

# print(f"Difference (30 -> 70 m², +40 m²): {diff_30_to_70:,.0f} kr")
# print(f"Difference (70 -> 120 m², +50 m²): {diff_70_to_120:,.0f} kr (50 * coef_ = {expected_diff_70_to_120:,.0f} kr)")

# Output Exercise 10:
#------------------

# Exercise 10 — Predicted prices:
#   30 m²: 1,639,472 kr
#   70 m²: 3,166,355 kr
#   120 m²: 5,074,959 kr
# Difference (30 -> 70 m², +40 m²): 1,526,883 kr
# Difference (70 -> 120 m², +50 m²): 1,908,604 kr (50 * coef_ = 1,908,604 kr)
#----------------------------------------------------------------------------

# Written answer Ex.10 (Does the difference between them match the coefficient?):
# Yes. In linear regression, the relationship is constant: 
# adding 50 m² (from 70 to 120 m²) increases the predicted price 
# by 50 * coef_ (about 50 * 38,172 ≈ 1,908,600 kr, or ~1.9 million kr),
# and adding 40 m² (from 30 to 70 m²) increases it by 40 * coef_.
#----------------------------------------------------------------



# Exercise 11 (challenge)
# Train a new model with two features, area_m2 and distance_center_km. 
# Predict a 70 m² apartment 1 km from the centre and one 8 km from the centre. 
# How big is the difference?
# Expected: About 3 503 000 kr and 2 714 000 kr: about 789 000 kr cheaper 8 km from the centre.
#---------------------------------------------------------------------------------------

from sklearn.linear_model import LinearRegression

X_two = df[["area_m2", "distance_center_km"]]
y = df["price_kr"]

model_two = LinearRegression()
model_two.fit(X_two, y)

print("\nExercise 11 — Coefficients (area_m2, distance_center_km):", model_two.coef_)
print("Exercise 11 — Intercept:", model_two.intercept_)

# Predict 70 m² apartment at 1 km vs 8 km from the centre
apartments_70 = pd.DataFrame({
    "area_m2": [70, 70],
    "distance_center_km": [1, 8]
})
preds_70 = model_two.predict(apartments_70)

price_1km = preds_70[0]
price_8km = preds_70[1]
price_diff = price_1km - price_8km

print(f"Predicted price (70 m², 1 km from centre): {price_1km:,.0f} kr")
print(f"Predicted price (70 m², 8 km from centre): {price_8km:,.0f} kr")
print(f"Difference (1 km vs 8 km): {price_diff:,.0f} kr cheaper 8 km from the centre")


# Output Exercise 11:
#------------------

# Exercise 11 — Coefficients (area_m2, distance_center_km): [  38992.50758376 -112694.67224942]
# Exercise 11 — Intercept: 886175.381213177
# Predicted price (70 m², 1 km from centre): 3,502,956 kr
# Predicted price (70 m², 8 km from centre): 2,714,094 kr
# Difference (1 km vs 8 km): 788,863 kr cheaper 8 km from the centre
#-------------------------------------------


# Written answer Ex.11 (How big is the difference?):
#-----------------------------------------------
# A 70 m² apartment 1 km from the centre is predicted at about 3,503,000 kr, while the same
# 70 m² apartment 8 km from the centre is predicted at about 2,714,000 kr.
# The difference is about 789,000 kr (7 km * ~112,700 kr/km cheaper further from the centre).