from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

DATA = Path(__file__).parent
digits = load_digits() # built into scikit-learn, no file needed
churn = pd.read_csv(DATA / "churn.csv")

# Exercise 1:

# Look at the data: print digits.data.shape and digits.target[:10]. 
# Then show the first image with plt.imshow(digits.images[0], cmap="Greys") and plt.show().
#   Expected: Each image is 8 × 8 = 64 pixels, so every row has 64 features. 
# (1797, 64) and [0 1 2 3 4 5 6 7 8 9].

# print("Shape:", digits.data.shape)
# print("First 10 targets:", digits.target[:10])

# Each image is 8 x 8 = 64 pixels, so every sample in digits.data has 64 features.
# plt.imshow(digits.images[0], cmap="Greys")
# plt.title(f"Label: {digits.target[0]}")
# plt.show()

# Output Exercise 1:
#---------------------
# Shape: (1797, 64)
# First 10 targets: [0 1 2 3 4 5 6 7 8 9]
#----------------------------------------


# Exercise 2:

# Split the digits with test_size=0.2, random_state=42 and stratify. 
# Train a LogisticRegression(max_iter=5000) as a baseline and print the accuracy.
#   Expected: About 0.958.

from sklearn.linear_model import LogisticRegression

X_d_train, X_d_test, y_d_train, y_d_test = train_test_split(
    digits.data,
    digits.target,
    test_size=0.2,
    random_state=42,
    stratify=digits.target,
)

baseline_clf = LogisticRegression(max_iter=5000)
baseline_clf.fit(X_d_train, y_d_train)

print("Baseline LogisticRegression test accuracy:", baseline_clf.score(X_d_test, y_d_test))

# Exercise 3:

# Your first neural network: MLPClassifier(hidden_layer_sizes=(50,), max_iter=1000, random_state=42).
# Scale the pixels first: divide X by 16 (the largest pixel value). 
# Print the accuracy.
#   Expected: About 0.983. Neural network results can differ a little between computers and versions.


# Exercise 4:

# Print the confusion matrix for the network. Which digits does it mix up?
#    Expected: The big numbers are on the diagonal (correct). 
#    Look for numbers outside the diagonal: row = the real digit, column = the guess.


# Exercise 5:

# Try different network sizes: (5,), (20,), (100,) and (100, 50). Print the accuracy for each. 
# Does bigger always mean better?
#   Expected: (5,): 0.928, (20,): 0.981, (100,): 0.981, (100, 50): 0.981. 
#   A ConvergenceWarning for (5,) is normal.



# Exercise 6:

# Plot how the network learned: plt.plot(mlp.loss_curve_), with 'epoch' and 'loss' as axis labels. 
# What happens to the loss over time? 
# How many epochs did it train (mlp.n_iter_)?
#   Expected: The loss drops fast at the start, then flattens out. 
#   Training stops when the loss doesn't improve any more. About 350 epochs.



# Exercise 7:

# Find the first test image the network gets wrong. 
# Show it, and print the real digit and the network's guess. 
# Would you have guessed right?
#   Expected: The first wrong one is a 6 that the network guesses is an 8.



# Exercise 8:

# Scaling matters. Train MLPClassifier(hidden_layer_sizes=(20,), max_iter=1000, random_state=42)
# on the churn data (same split as before, with stratify), first without scaling, 
# then in a pipeline with StandardScaler: make_pipeline(StandardScaler(), MLPClassifier(...)). 
# Compare accuracy and recall for churn = 1.
#   Expected: Same accuracy (0.85) both times, but recall doubles from 0.12 to 0.24 with scaling.
#   Accuracy alone hides that.



# Exercise 9 · written answer:

# The webshop asks: 'Should we use a neural network to predict churn, or the logistic regression
# from earlier?' Give your advice and two reasons.



# Exercise 10 (challenge):

# Try MLPRegressor on the apartments (get_dummies, the same split as before), 
# in a pipeline with StandardScaler, hidden_layer_sizes=(50 50), max_iter=5000, random_state=42. 
# Compare R² with LinearRegression. Tip: also try scaling y.
#   Expected: MLP about 0.90, LinearRegression about 0.93: 
#       the simple model wins on this small dataset.


