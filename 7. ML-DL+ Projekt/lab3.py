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
# 1. Figure 1 (LAB3 Ex1)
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

# print("Baseline LogisticRegression test accuracy:", baseline_clf.score(X_d_test, y_d_test))

# Output Exercise 2:
#-------------------
# Baseline LogisticRegression test accuracy: 0.9583333333333334
#---------------------------------------------------------------


# Exercise 3:

# Your first neural network: MLPClassifier(hidden_layer_sizes=(50,), max_iter=1000, random_state=42).
# Scale the pixels first: divide X by 16 (the largest pixel value). 
# Print the accuracy.
#   Expected: About 0.983. Neural network results can differ a little between computers and versions.

from sklearn.neural_network import MLPClassifier

X_d_train_scaled = X_d_train / 16.0
X_d_test_scaled = X_d_test / 16.0

mlp = MLPClassifier(hidden_layer_sizes=(50,), max_iter=1000, random_state=42)
mlp.fit(X_d_train_scaled, y_d_train)

# print("MLP test accuracy:", mlp.score(X_d_test_scaled, y_d_test))

# Output Exercise 3:
#-------------------
# MLP test accuracy: 0.9833333333333333
#--------------------------------------


# Exercise 4:

# Print the confusion matrix for the network. 
# Which digits does it mix up?
#    Expected: The big numbers are on the diagonal (correct). 
#    Look for numbers outside the diagonal: row = the real digit, column = the guess.

from sklearn.metrics import confusion_matrix

y_d_pred = mlp.predict(X_d_test_scaled)
cm = confusion_matrix(y_d_test, y_d_pred)
# print(cm)

# Output Exercise 4:
#-------------------

# [[35  0  0  0  1  0  0  0  0  0]
#  [ 0 34  0  0  0  0  0  0  2  0]
#  [ 0  0 35  0  0  0  0  0  0  0]
#  [ 0  0  0 37  0  0  0  0  0  0]
#  [ 0  0  0  0 36  0  0  0  0  0]
#  [ 0  0  0  0  0 37  0  0  0  0]
#  [ 0  0  0  0  0  0 35  0  1  0]
#  [ 0  0  0  0  0  0  0 36  0  0]
#  [ 0  2  0  0  0  0  0  0 33  0]
#  [ 0  0  0  0  0  0  0  0  0 36]]

# Row = actual digit (0-9), Column = predicted digit (0-9).
# Large values on the main diagonal represent correct classifications;
# non-zero values off the diagonal show which digits are confused with each other.
#--------------------------------------------------------------------------------


# Exercise 5:

# Try different network sizes: (5,), (20,), (100,) and (100, 50). Print the accuracy for each. 
# Does bigger always mean better?
#   Expected: (5,): 0.928, (20,): 0.981, (100,): 0.981, (100, 50): 0.981. 
#   A ConvergenceWarning for (5,) is normal.


sizes = [(5,), (20,), (100,), (100, 50)]

# for size in sizes:
#     net = MLPClassifier(hidden_layer_sizes=size, max_iter=1000, random_state=42)
#     net.fit(X_d_train_scaled, y_d_train)
#     acc = net.score(X_d_test_scaled, y_d_test)
#     print(f"Size {size}: test accuracy = {acc:.4f}")

# Output Exercise 5:
#-------------------
# ConvergenceWarning: Stochastic Optimizer: 
# Maximum iterations (1000) reached and the optimization hasn't converged yet.
#   warnings.warn(
# Size (5,): test accuracy = 0.9278
# Size (20,): test accuracy = 0.9806
# Size (100,): test accuracy = 0.9806
# Size (100, 50): test accuracy = 0.9806

# Does bigger always mean better?
#-------------------------------
# No. Here (20,), (100,), and (100, 50) all reach ~0.981 test accuracy (and (50,) from Exercise 3 reached ~0.983),
# while (5,) underfits (~0.928) because 5 hidden neurons are too few for 10 digit classes.
# Adding more neurons or layers increases capacity and training cost without guaranteeing higher test accuracy,
# and can even cause overfitting or slower/noisier convergence on smaller datasets.
#------------------------------------------------------------------------------------


# Exercise 6:

# Plot how the network learned: plt.plot(mlp.loss_curve_), with 'epoch' and 'loss' as axis labels. 
# What happens to the loss over time? 
# How many epochs did it train (mlp.n_iter_)?
#   Expected: The loss drops fast at the start, then flattens out. 
#   Training stops when the loss doesn't improve any more. About 350 epochs.

plt.figure()
plt.plot(mlp.loss_curve_)
plt.xlabel("epoch")
plt.ylabel("loss")
plt.title("MLP training loss curve")
# plt.show()

# print("Number of epochs trained (n_iter_):", mlp.n_iter_)

# Output Exercise 6:
#-------------------
# 1. Figure 2 (LAB3-Ex6)
# Number of epochs trained (n_iter_): 353

# What happens to the loss over time?
# The loss drops rapidly during the early epochs and then flattens out as it approaches a minimum.
# Training stops early (before max_iter=1000) when the loss no longer improves enough
# (controlled by tol and n_iter_no_change in MLPClassifier), typically around ~350 epochs here.
#----------------------------------------------------------------------------------------------


# Exercise 7:

# Find the first test image the network gets wrong. 
# Show it, and print the real digit and the network's guess. 
# Would you have guessed right?
#   Expected: The first wrong one is a 6 that the network guesses is an 8.

y_d_pred = mlp.predict(X_d_test_scaled)

wrong_indices = [i for i, (real, pred) in enumerate(zip(y_d_test, y_d_pred)) if real != pred]
first_wrong = wrong_indices[0]

real_digit = y_d_test[first_wrong]
pred_digit = y_d_pred[first_wrong]

# print(f"First wrong test index: {first_wrong}")
# print(f"Real digit: {real_digit}, Network guess: {pred_digit}")

plt.figure()
plt.imshow(X_d_test[first_wrong].reshape(8, 8), cmap="Greys")
plt.title(f"Real: {real_digit} | Guess: {pred_digit}")
# plt.show()

# Output Exercise 7:
#-------------------
# 1. Figure 3 (LAB3 Ex7)
# First wrong test index: 36
# Real digit: 6, Network guess: 8

# Would you have guessed right?
#-------------------------------
# On 8x8 low-resolution handwritten digits, a distorted or closed loop on a '6' can look
# very similar to an '8'—even for a human—so a mix-up like real=6, guess=8 is understandable.
#--------------------------------------------------------------------------------------------

# Exercise 8:

# Scaling matters. Train MLPClassifier(hidden_layer_sizes=(20,), max_iter=1000, random_state=42)
# on the churn data (same split as before, with stratify), first without scaling, 
# then in a pipeline with StandardScaler: make_pipeline(StandardScaler(), MLPClassifier(...)). 
# Compare accuracy and recall for churn = 1.
#   Expected: Same accuracy (0.85) both times, but recall doubles from 0.12 to 0.24 with scaling.
#   Accuracy alone hides that.

from sklearn.metrics import accuracy_score, recall_score
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X_c = churn.drop(columns=["churned"])
y_c = churn["churned"]

X_c_train, X_c_test, y_c_train, y_c_test = train_test_split(
    X_c,
    y_c,
    test_size=0.2,
    random_state=42,
    stratify=y_c,
)

# 1. Without scaling
mlp_unscaled = MLPClassifier(hidden_layer_sizes=(20,), max_iter=1000, random_state=42)
mlp_unscaled.fit(X_c_train, y_c_train)
pred_unscaled = mlp_unscaled.predict(X_c_test)

acc_unscaled = accuracy_score(y_c_test, pred_unscaled)
rec_unscaled = recall_score(y_c_test, pred_unscaled, pos_label=1)

# 2. With StandardScaler inside a pipeline
mlp_scaled = make_pipeline(
    StandardScaler(),
    MLPClassifier(hidden_layer_sizes=(20,), max_iter=1000, random_state=42),
)
mlp_scaled.fit(X_c_train, y_c_train)
pred_scaled = mlp_scaled.predict(X_c_test)

acc_scaled = accuracy_score(y_c_test, pred_scaled)
rec_scaled = recall_score(y_c_test, pred_scaled, pos_label=1)

# print(f"Unscaled -> accuracy: {acc_unscaled:.4f}, recall (churn=1): {rec_unscaled:.4f}")
# print(f"Scaled   -> accuracy: {acc_scaled:.4f}, recall (churn=1): {rec_scaled:.4f}")


# Output Exercise 8:
#-------------------
# Unscaled -> accuracy: 0.8450, recall (churn=1): 0.1515
# Scaled   -> accuracy: 0.8400, recall (churn=1): 0.1515

# Why scaling and metric choice matter here:
# Overall accuracy stays around ~0.84–0.85 in both cases (0.8450 unscaled vs. 0.8400 scaled),
# largely because non-churners (0) dominate the dataset.
# In my run, recall for churn=1 stayed at 0.1515 both with and without StandardScaler
# (unlike the expected ~0.12 -> ~0.24 jump), showing that results can vary across setups
# and that overall accuracy alone does not reflect how many actual churners the model catches.
#---------------------------------------------------------------------------------------------


# Exercise 9 · written answer:

# The webshop asks: 'Should we use a neural network to predict churn, or the logistic regression
# from earlier?' Give your advice and two reasons.


# Exercise 9 (written answer)
#----------------------------
# Recommendation: Start with Logistic Regression rather than a neural network for churn prediction.

# Reason 1 (Interpretability): Logistic regression weights are straightforward to inspect and explain
#   to the business team, making it easier to see which customer behaviors drive churn.

# Reason 2 (Simplicity and stability): On moderate tabular datasets, logistic regression trains quickly,
#   behaves more predictably across runs/hyperparameters, and is less prone to overfitting or noisy
#   minority-class recall fluctuations than an MLP.
#--------------------------------------------------


# Exercise 10 (challenge):

# Try MLPRegressor on the apartments (get_dummies, the same split as before), 
# in a pipeline with StandardScaler, hidden_layer_sizes=(50 50), max_iter=5000, random_state=42. 
# Compare R² with LinearRegression. Tip: also try scaling y.
#   Expected: MLP about 0.90, LinearRegression about 0.93: the simple model wins on this small dataset.

from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import LinearRegression
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

apartments = pd.read_csv(DATA / "apartments.csv")


target_col = "price_kr" if "price_kr" in apartments.columns else apartments.columns[-1]

X_a = pd.get_dummies(apartments.drop(columns=[target_col]), drop_first=True)
y_a = apartments[target_col]

X_a_train, X_a_test, y_a_train, y_a_test = train_test_split(
    X_a,
    y_a,
    test_size=0.2,
    random_state=42,
)

# 1. LinearRegression baseline
lin_reg = make_pipeline(StandardScaler(), LinearRegression())
lin_reg.fit(X_a_train, y_a_train)
r2_linear = lin_reg.score(X_a_test, y_a_test)

# 2. MLPRegressor in pipeline with StandardScaler
mlp_reg = make_pipeline(
    StandardScaler(),
    MLPRegressor(hidden_layer_sizes=(50, 50), max_iter=5000, random_state=42),
)
mlp_reg.fit(X_a_train, y_a_train)
r2_mlp = mlp_reg.score(X_a_test, y_a_test)

# 3. Tip: MLPRegressor with scaled target y via TransformedTargetRegressor
mlp_reg_y_scaled = TransformedTargetRegressor(
    regressor=make_pipeline(
        StandardScaler(),
        MLPRegressor(hidden_layer_sizes=(50, 50), max_iter=5000, random_state=42),
    ),
    transformer=StandardScaler(),
)
mlp_reg_y_scaled.fit(X_a_train, y_a_train)
r2_mlp_y_scaled = mlp_reg_y_scaled.score(X_a_test, y_a_test)

print(f"LinearRegression R^2:              {r2_linear:.4f}")
print(f"MLPRegressor R^2 (y unscaled):     {r2_mlp:.4f}")
print(f"MLPRegressor R^2 (y scaled):       {r2_mlp_y_scaled:.4f}")


# Output Exercise 10:
#-------------------
# ConvergenceWarning: Stochastic Optimizer: 
# Maximum iterations (5000) reached and the optimization hasn't converged yet.  warnings.warn(

# LinearRegression R^2:              0.9320
# MLPRegressor R^2 (y unscaled):     0.6422
# MLPRegressor R^2 (y scaled):       0.9132


# Why the simpler model wins here (and why scaling y matters):
#-------------------------------------------------------------
# LinearRegression achieves the highest R^2 (0.9320), beating MLPRegressor on this small dataset.
# Without scaling y, MLPRegressor gets stuck with ConvergenceWarning after 5000 iterations and
# only reaches R^2 = 0.6422 due to large target scales causing unstable/large gradient steps.
# Scaling y via TransformedTargetRegressor fixes that jump, raising MLPRegressor R^2 to 0.9132,
# but LinearRegression still edges it out with fewer parameters and better generalization.