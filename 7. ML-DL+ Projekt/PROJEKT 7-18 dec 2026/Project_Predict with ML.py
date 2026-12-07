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