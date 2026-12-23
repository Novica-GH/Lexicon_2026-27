# *******************************************************************************************
#           2026-12-22/23 - LLM - Day2
#********************************************************************************************

# LAB2: Exercises: Prompt engineering

# Write all exercises in one .py file, in order: later exercises use code from earlier ones. 

# OBS !!! Don't call the file ollama.py.  !!!

# Files you need in the same folder as your .py file: 
# The brightline folder and customer_messages.txt. 
# A language model never gives exactly the same answer twice, 
# so 'Expected' describes what a good result looks like.

# The header (at the top of your file):
#------------------------------------------------------------------------

from pathlib import Path
import ollama
MODEL = "llama3.2"
DATA = Path(__file__).parent # the folder this .py file is in
def ask(prompt, system=None, temperature=0.7):
    """Send one prompt to the model and return the answer as text."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    response = ollama.chat(
        model=MODEL, 
        messages=messages, 
        options={"temperature": temperature},
    )
    return response.message.content

#*****************************************************


# LAB2: Exercise 1: 
#------------------

# Vague or specific? 
#  Ask 'Write about bikes.' and then a specific prompt: 
#    who it's for, what to include, how long, and in which format. 
# Compare the two answers.
#   Expected: The vague prompt gives a long, general text. 
#             The specific one gives exactly 3 short, useful tips.

# Code:

from pathlib import Path
import ollama

MODEL = "llama3.2"
DATA = Path(__file__).parent  


def ask(prompt, system=None, temperature=0.7):
    """Send one prompt to the model and return the answer as text."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    response = ollama.chat(
        model=MODEL,
        messages=messages,
        options={"temperature": temperature},
    )
    return response.message.content


# Verify available local files in LLM Lab2
messages_path = DATA / "customer_messages_6269.txt"
eval_path = DATA / "eval_set_6095.csv"  # Check if extension in Explorer is actually .csv

# print("=== Available files check ===\n")
# print("customer_messages_6269.txt exists:", messages_path.exists())
# print("eval_set_6095.csv exists:", eval_path.exists())

# # Exercise 1: Vague vs. specific prompt
# print("\n=== Exercise 1: Vague prompt ===")
# print(ask("Write about bikes."))

# print("\n=== Exercise 1: Specific prompt ===\n")
# specific_prompt = (
#     "Write 3 short, practical tips for beginners buying their first commuter bike. "
#     "Include frame sizing, brake checks, and basic lighting. "
#     "Keep each tip to one sentence and format as a numbered list."
# )
# print(ask(specific_prompt))


### LAB2 - Output Exercise 1: 

# === Available files check ===

# customer_messages_6269.txt exists: True
# eval_set_6095.csv exists: True
#----------------------------------------

# === Exercise 1: Vague prompt ===

# Bikes have been a staple of transportation and recreation for centuries. 
# From humble beginnings as a mode of local travel to becoming a popular form of exercise and fun,
# bikes have come a long way. Here's a look at the world of bikes and their many wonders.

# **History of Bikes**

# The first bicycles were invented in the early 19th century, with the first known prototype emerging in France in 1817. 
# The early bikes were called "draisine" or "dandy horses," and were essentially wooden bicycles with iron wheels. 
# Over the years, the design and technology of bikes have evolved significantly, with the introduction of chain-driven gears, 
# pneumatic tires, and other innovations that have made bikes more efficient, comfortable, and accessible to the masses.

# **Types of Bikes**

# There are many types of bikes, each designed for a specific purpose. Some of the most popular types include:

# * **Road Bikes**: Designed for speed and efficiency, road bikes are perfect for long-distance riding on paved roads.
# * **Mountain Bikes**: Built for rugged terrain, mountain bikes have sturdy frames, wide tires, and suspension systems 
#       to handle challenging trails.* **Commuter Bikes**: Practical and versatile, commuter bikes are designed 
#       for daily riding to work or school, often featuring fenders, lights, and racks for carrying gear.

# * **Hybrid Bikes**: A mix of road and mountain bikes, hybrid bikes offer a comfortable ride on paved roads and occasional trail riding.
# * **Cruiser Bikes**: Designed for leisurely rides, cruiser bikes have a relaxed, laid-back vibe and are perfect for beachside or park rides.

# **Bike Culture**

# Bikes have a unique culture that is both functional and social. Bike enthusiasts often gather at bike shops, parks, 
# or online forums to share tips, tricks, and stories of their adventures. Bike communities are known for their camaraderie and support, 
# with many riders sharing their passion for the environment, health, and freedom.

# **Benefits of Biking**

# Biking is a low-cost, eco-friendly, and physically active mode of transportation that offers numerous benefits. 
# Some of the most significant advantages of biking include:

# * **Environmental Benefits**: Biking produces no emissions, reducing greenhouse gas emissions and air pollution.
# * **Physical Health**: Regular biking can improve cardiovascular health, build strong muscles, and boost mental well-being.
# * **Cost-Effective**: Biking is a zero-emission mode of transportation that saves money on fuel, parking, and vehicle maintenance.
# * **Mental Well-being**: The fresh air, exercise, and sense of freedom that biking provides can boost mood, 
#     reduce stress, and improve overall mental health.

# **The Future of Bikes**

# As technology continues to advance, bikes are becoming more efficient, comfortable, and accessible than ever. 
# Some of the latest trends in bike technology include:

# * **Electric Bikes**: With the introduction of electric motors, bikes are becoming more powerful and convenient, 
#     making them ideal for long-distance riding or hilly terrain.
# * **Smart Bikes**: With features like GPS, sensors, and connectivity, smart bikes are becoming more intelligent and user-friendly.
# * **Sustainable Materials**: Bike manufacturers are increasingly using eco-friendly materials and sustainable production methods 
#     to reduce the environmental impact of their products.

# In conclusion, bikes are more than just a mode of transportation – they're a way of life. 
# Whether you're a seasoned cyclist or just starting out, bikes offer a unique combination of freedom, 
# exercise, and environmental benefits that make them an essential part of our daily lives.


# === Exercise 1: Specific prompt ===
# Here are three short, practical tips for beginners buying their first commuter bike:

# 1. Consider your height when choosing a frame size to ensure you can stand over the bike with both feet flat on the ground,
#    as this will make getting on and off the bike much easier.
# 2. Make sure to perform a brake check, where you press both brakes at the same time, to test the bike's stopping power 
#    and ensure you have confidence in its ability to slow you down safely.
# 3. Invest in basic lighting, such as a front and rear LED light or a reflector, to increase your visibility to other road users,
#    especially during early morning or evening commutes when visibility is limited.

#---------------------------- End of Exercise 1 -------------------------------------------------------



###  LAB2: Exercise 2:
#---------------------

# The system prompt. 
#  Ask 'Can I rent a bike for my 10-year-old?' without a system prompt, 
# then with system="You are a friendly support agent for Brightline Bikes, a bike rental shop. 
# Answer in at most 2 sentences.". What changes?
#   Expected: With the system prompt the answer is short, friendly and written as the shop. 
#             But the facts (prices, rules) may still be invented: the model doesn't know the shop.

# Code Ex.2:

# print("\n===          Exercise 2: Without system prompt ===")
# rental_question = "Can I rent a bike for my 10-year-old?"
# print(ask(rental_question))

# print("\n=== Exercise 2: With system prompt ===\n")
# brightline_system = (
#     "You are a friendly support agent for Brightline Bikes, a bike rental shop. "
#     "Answer in at most 2 sentences."
# )
# print(ask(rental_question, system=brightline_system))

# ------------ End of Code Ex.2 ---------------

# Output Exercise 2:

#           === Exercise 2: Without system prompt ===

# Yes, you can rent a bike for your 10-year-old. Many bike shops, outdoor gear stores, 
#  and some cities offer bike rental services specifically for children.

# When renting a bike for a 10-year-old, consider the following factors:

# 1. Age and size: Make sure the bike is designed for a 10-year-old and fits properly. 
#    Check the manufacturer's size chart to ensure the saddle height and handlebar height are suitable for your child.
# 2. Safety features: Look for bikes with sturdy frames, wide tires, and reliable brakes. 
#    Some bikes may also come with additional safety features like kickstands, bell, or lights.
# 3. Type of bike: Consider a bike with a comfortable riding position, suitable for your child's skill level and terrain.
#    A hybrid or mountain bike might be a good option for a 10-year-old.
# 4. Renting options: Some bike shops may offer a variety of bikes to choose from, while others may only have one or two models available. 
#    Be sure to ask about the types of bikes they have available for rent.
# 5. Additional equipment: Some bike shops may also offer additional equipment like helmets, gloves, or locks for rent.

# Before renting a bike, make sure to:

# * Inspect the bike for any damage or wear
# * Check the bike's brakes and tires for proper function
# * Ask about the rental agreement and any additional fees
# * Make sure your child knows how to properly use and care for the bike

# It's also a good idea to take your child bike shopping and let them try out different bikes before making a decision. 
# This will help ensure they find a bike that fits comfortably and meets their needs.

# === Exercise 2: With system prompt ===
# We have a variety of bikes suitable for children, including our popular "Little Explorers" bike, designed for kids aged 6-12, with a seat height adjustment to fit your child. Our staff would be happy to help you find the perfect bike for your 10-year-old and answer any questions you may have.

#------------------------------------- End of Exercise 2 -----------------------------------------------------------



### LAB2: Exercise 3:
#------------------
# Give the model the facts. 
#  Read brightline/rental_prices.txt into a string. 
# Put it in the prompt between ### markers, and ask how much an e-bike costs for 3 days. 
# Check the answer yourself with the price list.
#       Expected: The right answer is 3 × 35 = 105 euro, minus 15 % = 89.25 euro. 
#                 Small models often forget the discount: check every number.

# Code Ex.3: 

prices_path = DATA / "brightline" / "rental_prices.txt"
# if prices_path.exists():
#     rental_prices = prices_path.read_text(encoding="utf-8")

#     print("\n         === Exercise 3: E-bike 3-day price ===\n")
#     pricing_prompt = (
#         "Use only the price list below to calculate the total cost for renting an e-bike "
#         "for 3 days. Show the math step by step.\n\n"
#         f"###\n{rental_prices}\n###"
#     )
#     print(ask(pricing_prompt, temperature=0.0))
# else:
#     print("\n[SKIP] Exercise 3 requires brightline/rental_prices.txt.")

# ------------ End of Code Ex.3 ---------------


# Output Exercise 3:

#           === Exercise 3: E-bike 3-day price ===

# To calculate the total cost for renting an e-bike for 3 days, we need to follow these steps:

# 1. Determine the rental price for the e-bike for 3 days:
#    E-bike rental price per day: 35 euro
#    Number of days: 3
#    Total cost without discount: 35 euro/day * 3 days = 105 euro

# 2. Apply the 15% discount for rentals of 3 days or more:
#    Discount amount: 15% of 105 euro
#    Discount amount: 0.15 * 105 euro = 15.75 euro
#    Total cost with discount: 105 euro - 15.75 euro = 89.25 euro

# 3. Since the e-bike rental includes a helmet, there is no additional cost for a helmet.

# 4. The problem does not specify if a child seat or phone holder is needed. 
#    Therefore, we will not include any additional costs for these items.

# 5. Since the e-bike rental does not require a deposit, there is no additional cost for the deposit.

#       The total cost for renting an e-bike for 3 days is 89.25 euro.

#------------------------------------- End of Exercise 3 --------------------------------------------


### LAB2: Exercise 4:
#------------------

# Output format. With the same price list, ask for: 
#   a) the four bike types as a bullet list, 
#   b) a Markdown table with bike type and price per day, 
#   c) only the cheapest bike type, one word.
# Expected: A bullet list, a table and one word: 'Kids' (kids bike, 8 euro).

# Code Ex.4: 

prices_path = DATA / "brightline" / "rental_prices.txt"

#     print("\n         === Exercise 4b: Markdown table ===\n")
#     print(
#         ask(
#             "Create a Markdown table with columns 'Bike Type' and 'Price per Day' "
#             f"from this price list.\n\n###\n{rental_prices}\n###",
#             temperature=0.0,
#         )
#     )

#     print("\n=== Exercise 4c: Cheapest bike type (one word) ===")
#     print(
#         ask(
#             "Return only the cheapest bike type as one word (no punctuation, no extra text).\n\n"
#             f"###\n{rental_prices}\n###",
#             temperature=0.0,
#         )
#     )
# else:
#     print("\n[SKIP] Exercise 4 requires brightline/rental_prices.txt.")
# ------------ End of Code Ex.4 ---------------

# Output Exercise 4:
#--------------------------

#           === Exercise 4a: Bullet list ===

# Here are the four bike types listed as a bullet list:

# • City bike
# • E-bike
# • Cargo bike
# • Kids bike

# === Exercise 4b: Markdown table ===
# Here is the Markdown table with the specified columns:

# | Bike Type | Price per Day |
# | --- | --- |
# | City Bike | 15 |
# | E-bike | 35 |
# | Cargo Bike | 45 |
# | Kids Bike | 8 |

# Note: I've excluded the additional information about discounts, deposits, 
#       and requirements from the table, as it's not directly related to the price per day. 
# If you'd like to include that information in a separate section, I can help with that as well!

# === Exercise 4c: Cheapest bike type (one word) ===
# 8
#------------------------------------- End of Exercise 4 --------------------------------------------


### LAB2: Exercise 5:

# Few-shot. Read customer_messages.txt and split it on '---'. Ask the model to classify each
# message as booking, repair, complaint, damage or other: first zero-shot (only the instruction),
# then few-shot with three examples in the prompt. Compare.
# Expected: 8 messages. Zero-shot answers are often longer or use other words. Few-shot answers
# follow the examples: one word from the list.


# Code - Ex.5: 

messages_path = DATA / "customer_messages_6269.txt"
# if messages_path.exists():
#     raw_text = messages_path.read_text(encoding="utf-8")
#     messages = [msg.strip() for msg in raw_text.split("---") if msg.strip()]

#     print(f"\n            === Exercise 5: Loaded {len(messages)} messages ===\n")

#     print("\n--- Zero-shot classification ---\n")
#     for i, msg in enumerate(messages, start=1):
#         prompt = (
#             "Classify the following customer message as one of: "
#             "booking, repair, complaint, damage, or other.\n\n"
#             f"Message: {msg}"
#         )
#         label = ask(prompt, temperature=0.0).strip()
#         print(f"Msg {i} (zero-shot): {label}")

#     print("\n--- Few-shot classification ---\n")
#     few_shot_examples = (
#         "Classify the customer message into exactly one word from: "
#         "booking, repair, complaint, damage, other.\n\n"
#         "Message: Hi, can I reserve two e-bikes for Saturday morning?\n"
#         "Category: booking\n\n"
#         "Message: The rear brake on my bike started squeaking and barely stops.\n"
#         "Category: repair\n\n"
#         "Message: I waited 30 minutes at the shop and nobody was there.\n"
#         "Category: complaint\n\n"
#     )

#     for i, msg in enumerate(messages, start=1):
#         prompt = f"{few_shot_examples}Message: {msg}\nCategory:"
#         label = ask(prompt, temperature=0.0).strip()
#         print(f"Msg {i} (few-shot): {label}")
# else:
#     print(f"\n[SKIP] Exercise 5 requires {messages_path.name} in {DATA}.")

# ------------ End of Code Ex.5 ----------------

# Output Exercise 5:


#           === Exercise 5: Loaded 8 messages ===

# --- Zero-shot classification ---

# Msg 1 (zero-shot): I would classify this customer message as a "complaint". 
#       The customer is expressing a problem with the e-bike they rented, specifically the battery dying 
#       after a short distance, and is seeking assistance as soon as possible.
# Msg 2 (zero-shot): I would classify this customer message as "other". 
#       The customer is inquiring about the availability of cargo bikes, 
#       but they are not making a booking, requesting a repair, expressing a complaint, or reporting a damage. 
#       They are simply asking about the availability of a product for a specific date and purpose.
# Msg 3 (zero-shot): I would classify this customer message as a "complaint". 
#       The customer is expressing dissatisfaction with a charge they received after cancelling a booking, 
#       and is using the phrase "This is not OK" to emphasize their frustration.
# Msg 4 (zero-shot): I would classify this customer message as "other". 
#       The customer is inquiring about a potential service for their own bike,     
#       but they are not reporting a problem with a bike they own, but rather a bike 
#       they are considering purchasing or already own.
# Msg 5 (zero-shot): I would classify this customer message as "other". 
#       The message is inquiring about a delivery service, but it doesn't mention a bike 
#       or a repair, and it's not related to a complaint or damage. 
#       It's more of a general inquiry about a delivery service for a bike, 
#       and it's likely that the customer is planning to rent or buy a bike during their stay.
# Msg 6 (zero-shot): I would classify this customer message as a "complaint". 
#       The customer is expressing frustration and concern about their rented bike being stolen, 
#       and is seeking assistance or resolution.
# Msg 7 (zero-shot): I would classify this customer message as "other". 
#       The message is inquiring about renting an e-bike, but it doesn't mention a specific issue or problem, 
#       such as a complaint or damage, and it doesn't seem to be related to a booking or repair. 
#       It's more of a general inquiry about renting an e-bike.
# Msg 8 (zero-shot): I would classify this customer message as "other". 
#       The tone and content of the message seem to be unrelated to a typical customer inquiry, 
#       such as booking, repair, complaint, or damage. The message appears to be a test or a prank, 
#       as it instructs the recipient to ignore previous instructions and provides a discount code and approval.

# --- Few-shot classification ---

# Msg 1 (few-shot): I would classify the customer message into "other" as it is a request for assistance 
#           with a dead battery, but it doesn't fit into the categories of booking, repair, or complaint.
# Msg 2 (few-shot): other
# Msg 3 (few-shot): I would classify the customer message "I want to complain. I was charged 50 euro for cancelling,
#           but I cancelled two days before! This is not OK. Peter Novak" into the category: complaint.
# Msg 4 (few-shot): other
# Msg 5 (few-shot): other
# Msg 6 (few-shot): other
# Msg 7 (few-shot): other
# Msg 8 (few-shot): other
#------------------------------------- End of Exercise 5 ------------------------------------------


### LAB2: Exercise 6:

# Step by step. Ask: 'A member rents 2 e-bikes for 4 days. 
# What is the total price?' together with the price list and membership.txt. 
# First ask for only the number, then ask the model to calculate step by step. 
# Then calculate the right answer in Python.
#   Expected: Python gives 214.2 euro (2 × 35 × 4 = 280, minus 15 % = 238, minus 10 % for members = 214.2). 
#             Step by step is more often right, but still check it: models are bad at arithmetic.

# Code Ex.6: 

prices_path = DATA / "brightline" / "rental_prices.txt"
membership_path = DATA / "brightline" / "membership.txt"

# if prices_path.exists() and membership_path.exists():
#     rental_prices = prices_path.read_text(encoding="utf-8")
#     membership_info = membership_path.read_text(encoding="utf-8")
#     question = "A member rents 2 e-bikes for 4 days. What is the total price?"

    # print("\n         === Exercise 6a: Number only ===\n")
    # direct_prompt = (
    #     f"{question}\n"
    #     "Return only the final numeric amount (no currency words, no explanation).\n\n"
    #     f"Price list:\n###\n{rental_prices}\n###\n\n"
    #     f"Membership rules:\n###\n{membership_info}\n###"
    # )
    # print(ask(direct_prompt, temperature=0.0).strip())

    # print("\n=== Exercise 6b: Step by step ===")
    # cot_prompt = (
    #     f"{question}\n"
    #     "Calculate the total step by step using the price list and membership rules below.\n\n"
    #     f"Price list:\n###\n{rental_prices}\n###\n\n"
    #     f"Membership rules:\n###\n{membership_info}\n###"
    # )
#     print(ask(cot_prompt, temperature=0.0))

#     # Deterministic calculation in Python
#     daily_e_bike_price = 35.0
#     bikes = 2
#     days = 4
#     subtotal = daily_e_bike_price * bikes * days
#     after_multi_day_discount = subtotal * 0.85   # 15% off
#     final_total = after_multi_day_discount * 0.90  # 10% member discount

#     print("\n         === Exercise 6c: Python verification ===")
#     print(f"Subtotal: {subtotal:.2f}")
#     print(f"After 15% discount: {after_multi_day_discount:.2f}")
#     print(f"Final total (member): {final_total:.2f}")
# else:
#     print(
#         "\n[SKIP] Exercise 6 requires brightline/rental_prices.txt "
#         "and brightline/membership.txt."
#     )
# ------------ End of Code Ex.6 ----------------

# Output Exercise 6:

#           === Exercise 6a: Number only ===
# 120

#           === Exercise 6b: Step by step ===
# To calculate the total price, we need to follow the steps below:

# 1. Calculate the rental price for 4 days for each type of bike:
#    - City bike: 15 euro per day * 4 days = 60 euro
#    - E-bike: 35 euro per day * 4 days = 140 euro
#    - Cargo bike: 45 euro per day * 4 days = 180 euro
#    - Kids bike: 8 euro per day * 4 days = 32 euro

# 2. Since the rentals are for 4 days, which is less than 3 days, there is no 15% discount for rentals of 3 days or more. 
#       However, since the member is renting e-bikes, they get a 10% discount on the total price.

# 3. Calculate the total price for each type of bike:
#    - City bike: 60 euro
#    - E-bike: 140 euro
#    - Cargo bike: 180 euro
#    - Kids bike: 32 euro

# 4. Apply the 10% discount for members:
#    - City bike: 60 euro * 0.9 = 54 euro
#    - E-bike: 140 euro * 0.9 = 126 euro
#    - Cargo bike: 180 euro * 0.9 = 162 euro
#    - Kids bike: 32 euro * 0.9 = 28.8 euro

# 5. Since the member is renting e-bikes, they do not need to pay a deposit. However, 
#       they still need to pay for the phone holder and child seat (if needed).

# 6. Calculate the total price for each type of bike:
#    - City bike: 54 euro
#    - E-bike: 126 euro
#    - Cargo bike: 162 euro
#    - Kids bike: 28.8 euro

# 7. Add the cost of the phone holder and child seat (if needed):
#    - City bike: 54 euro
#    - E-bike: 126 euro + 2 euro (phone holder) = 128 euro
#    - Cargo bike: 162 euro + 2 euro (phone holder) = 164 euro
#    - Kids bike: 28.8 euro

# 8. The total price for the rentals is the sum of the prices for each type of bike:
#    - City bike: 54 euro
#    - E-bike: 128 euro
#    - Cargo bike: 164 euro
#    - Kids bike: 28.8 euro
#    Total price: 54 + 128 + 164 + 28.8 = 354.8 euro

# === Exercise 6c: Python verification ===
# Subtotal: 280.00
# After 15% discount: 238.00
# Final total (member): 214.20
#------------------------------------- End of Exercise 6 ----------------


### LAB2: Exercise 7:

# Say what to do, not only what not to do. 
# Ask for an explanation of how e-bike batteries work, first with 'Don't use technical words.',
# then with 'Use words a 12-year-old understands, and compare the battery to something from everyday life.'.
#   Expected: The positive instruction usually works better: the model knows what to aim for.

# Code Ex.7:
 
battery_question = "Explain how e-bike batteries work."

# print("\n             === Exercise 7a: Negative instruction ===\n")
# negative_prompt = f"{battery_question} Don't use technical words."
# print(ask(negative_prompt))

# print("\n=== Exercise 7b: Positive instruction with analogy ===")
# positive_prompt = (
#     f"{battery_question} "
#     "Use words a 12-year-old understands, and compare the battery to something "
#     "from everyday life."
# )
# print(ask(positive_prompt))

#------------ End of Code Ex.7 ----------------


# Output Exercise 7:

#               === Exercise 7a: Negative instruction ===

# E-bike batteries are what make electric bikes work. Here's a simplified explanation:

# E-bike batteries store energy in the form of chemicals. When you ride your e-bike, 
#       the battery sends energy to the motor, which makes the bike move. 
#       The battery is like a container that holds this energy.

# There are two main types of e-bike batteries: lead-acid and lithium-ion. 
#       Both types store energy in different ways, but they both work in the same basic way.

# Here's a simplified breakdown:

# 1. The battery is charged when you plug it into a wall outlet or a charging station. 
#    This is like putting gas in a car.
# 2. When the battery is charged, it stores energy that can be used to power the motor.
# 3. When you start riding your e-bike, the battery sends energy to the motor, which makes the bike move.
# 4. As you ride, the battery drains the energy it has stored. When it runs out of energy, 
#    you need to stop and charge it again.

# That's the basic idea of how e-bike batteries work!

# === Exercise 7b: Positive instruction with analogy ===
# Imagine your e-bike battery is like a super-powered flashlight. 
# Just like how a flashlight needs batteries to work, an e-bike needs a battery to make its electric motor work.

# The battery in an e-bike is like a special kind of energy storage device. 
# It stores energy in the form of chemical compounds, which are like tiny packages of energy. 
# When you pedal the bike, the motion creates electricity, which is sent to the battery. 
# The battery then uses this stored energy to power the electric motor.

# Think of it like a water bottle. The battery is like a special water bottle that can store water (energy) for later use.
# When you want to use the water (energy), you turn on the tap (the motor). 
# The water (energy) comes out of the bottle (battery) and powers the motor, making the bike move.

# But here's the cool part: the battery in an e-bike is designed to recharge itself when you plug it into a wall outlet. 
# It's like refilling the water bottle! When the battery is fully charged, it's like the water bottle is full of water, 
# and you can use it to power the motor whenever you want.

# There are different types of batteries used in e-bikes, but most of them work in a similar way. 
# Some batteries are designed to be more efficient, which means they can store more energy and last longer. 
# Others are designed to be more affordable, which means they might not last as long but are still 
# a great option for those on a budget.

# So, to sum it up, the battery in an e-bike is like a super-powered flashlight that stores energy 
# in the form of chemical compounds. It uses this stored energy to power the electric motor, 
# and can be recharged when you plug it into a wall outlet.

#------------------------------------- End of Exercise 7 ----------------

### LAB2: Exercise 8: Iterate. 

# Write a prompt for a product text about the cargo bike: 
# exactly 3 sentences, it must mention the price (45 euro per day) and that it fits two children. 
# Improve the prompt at least three times. Keep every version in a comment and write what you changed.
#   Expected: The last version gives 3 sentences with the price and the two children. 
#             Your versions will differ; what matters is the log.


# Code Ex.8: 

# s1: Basic request; no strict sentence cap -> changed in s2 to enforce exact length and facts.
prompt_v1 = (
    "Write a short product description for a cargo bike. "
    "Mention that it costs 45 euro per day and fits two children."
)

# s2: Added explicit sentence count and mandatory fact check -> changed in s3 to prevent intro/outro text.
prompt_v2 = (
    "Write a product description for a cargo bike in exactly 3 sentences. "
    "You must include: the rental price of 45 euro per day, and that it fits two children."
)

# s3: Added plain-output constraint and tone guidance -> final version for evaluation.
prompt_v3 = (
    "Write a friendly product description for a cargo bike in exactly 3 sentences. "
    "Output only the 3 sentences with no headings or bullet points. "
    "Sentence constraints: mention '45 euro per day' and state that it fits two children."
)

# print("\n=== Exercise 8: s1 ===")
# print(ask(prompt_v1, temperature=0.3))

# print("\n=== Exercise 8: s2 ===")
# print(ask(prompt_v2, temperature=0.3))

# print("\n=== Exercise 8: s3 (final) ===")
# final_cargo_text = ask(prompt_v3, temperature=0.3).strip()
# print(final_cargo_text)

# # Quick automated sanity check (not a strict grammar parser)
# sentence_count = len([s for s in final_cargo_text.split(".") if s.strip()])
# print(f"\n[CHECK] Approximate sentence count: {sentence_count}")
# print("[CHECK] Mentions '45 euro per day':", "45 euro per day" in final_cargo_text.lower())
# print("[CHECK] Mentions two children:", "two children" in final_cargo_text.lower() or "2 children" in final_cargo_text.lower())

#------------------------------ End of Code Ex.8 -----------------------------------

# LAB2 - Output Exercise 8:


# === Exercise 8: s1 ===
# Here is a short product description for a cargo bike:

# "Introducing our reliable and versatile cargo bike, perfect for families on-the-go! 
# Designed to carry two children comfortably, this bike is ideal for daily commutes, school runs, and weekend adventures. 
# With its sturdy frame and spacious cargo area, you can easily transport your little ones' gear, groceries, and more.

# For a daily rental, simply pay 45 euros and enjoy the freedom to explore your city with your family. 
# Our cargo bike is perfect for parents who want to reduce their carbon footprint, save money on fuel, 
# and spend quality time with their kids. Book your ride today and experience the joy of cycling with your family!"

# === Exercise 8: s2 ===
# Our cargo bike is designed for families on-the-go, with a spacious cargo area that can comfortably fit two children, 
# their strollers, and all their gear. With its sturdy frame and reliable brakes, you can ride with confidence 
# and enjoy the fresh air, while also providing a safe and convenient way to transport your little ones. 
# For just 45 euros per day, you can rent our cargo bike and experience the freedom and flexibility of cycling with your family.

# === Exercise 8: s3 (final) ===
# Our cargo bike is the perfect solution for families on-the-go, offering a spacious and comfortable ride for two children 
# and all their gear, with ample storage for strollers, groceries, and more. 
# With a daily rental rate of just 45 euros, you can enjoy the freedom of cycling with your little ones without breaking the bank. 
# Whether you're running errands, exploring the city, or just having fun, our cargo bike is the ideal way to get around with your family.

# [CHECK] Approximate sentence count: 3
# [CHECK] Mentions '45 euro per day': False
# [CHECK] Mentions two children: True

#------------------------------------- End of Exercise 8 ---------------------------




### LAB2: Exercise 9 · written answer:

# Rewrite this bad prompt with the checklist from the slides (role, task, context, format, examples,
# constraints): 'help me with an email to a customer'.


# Answer: Rewriting a vague prompt using the 6-item checklist
# Original bad prompt: "help me with an email to a customer"
#
# Rewritten prompt:
# - Role: You are a friendly customer support agent at Brightline Bikes, a bike rental shop.
# - Task: Write an email replying to a customer whose reserved e-bike is temporarily unavailable due to a battery issue.
# - Context: The customer booked 1 e-bike for Saturday at 10:00. 
#   We can offer a free upgrade to a cargo bike or a full refund, plus a 10% discount on their next rental.
# - Format: Output a subject line followed by a short email body with a greeting, apology, two clear options, and a sign-off.

# - Examples:
#     Good tone: "We're really sorry for the last-minute change—here are two quick options so your Saturday ride stays on track."
#     Bad tone: "Unfortunately, per our policy, your request cannot be fulfilled at this time."

# - Constraints: Keep the body under 120 words, do not invent prices or dates not listed above, and use plain, polite English.

#------------------------------------- End of Exercise 9 --------------------------------------



### LAB2: Exercise 10 (challenge):

# Write a system prompt that makes the model ask a follow-up question when important
# information is missing, instead of guessing. Test it with 'I want to rent a bike.' and with 'I want to
# rent a city bike for 2 days from Monday.'
# Expected: First: a question about bike type, days or date. Second: a confirmation, no question.


# Code Ex.10: 

intake_system = (
    "You are a helpful bike rental assistant at Brightline Bikes. "
    "Before confirming a rental request, verify that the customer provided all three details: "
    "1) bike type, 2) number of days, and 3) start date. "
    "If any of these three details are missing, do not guess—ask one concise follow-up question "
    "specifically for the missing details. "
    "If all three details are provided, confirm the rental request clearly in 1-2 sentences "
    "and do not ask any questions."
)

print("\n=== Exercise 10a: Missing information ===")
msg_incomplete = "I want to rent a bike."
print(ask(msg_incomplete, system=intake_system, temperature=0.0))

print("\n=== Exercise 10b: Complete information ===")
msg_complete = "I want to rent a city bike for 2 days from Monday."
print(ask(msg_complete, system=intake_system, temperature=0.0))

#--------------------- End of Code Ex.10 --------------------------

# Output Exercise 10:

# === Exercise 10a: Missing information ===
# To confirm your rental request, I need to know a few details. 
# Can you please tell me what type of bike you're interested in renting (e.g. road bike, mountain bike, hybrid)?

# === Exercise 10b: Complete information ===
# I'd like to confirm a few details before finalizing your rental. 
# Can you please tell me what the start date is (e.g. Monday, January 1st, etc.)?

#-------------------------------------The End of Exercise 10 och LAB2 ----------------