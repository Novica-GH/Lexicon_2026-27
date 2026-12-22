# LAB2: Exercises: Prompt engineering

# Write all exercises in one .py file, in order: later exercises use code from earlier ones. 

# OBS !!! Don't call the file ollama.py.  !!!

# Files you need in the same folder as your .py file: 
# The brightline folder and customer_messages.txt. 
# A language model never gives exactly the same answer twice, so 'Expected' describes what a good result looks like.

# The header (at the top of your file):
#---------------------------------------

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



# LAB2: Exercise 1: 

# Vague or specific? 
#  Ask 'Write about bikes.' and then a specific prompt: 
#    who it's for, what to include, how long, and in which format. 
# Compare the two answers.
#   Expected: The vague prompt gives a long, general text. 
#             The specific one gives exactly 3 short, useful tips.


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

print("=== Available files check ===\n")
print("customer_messages_6269.txt exists:", messages_path.exists())
print("eval_set_6095.csv exists:", eval_path.exists())

# Exercise 1: Vague vs. specific prompt
print("\n=== Exercise 1: Vague prompt ===")
print(ask("Write about bikes."))

print("\n=== Exercise 1: Specific prompt ===")
specific_prompt = (
    "Write 3 short, practical tips for beginners buying their first commuter bike. "
    "Include frame sizing, brake checks, and basic lighting. "
    "Keep each tip to one sentence and format as a numbered list."
)
print(ask(specific_prompt))

# LAB2 - Output Exer 1: 

# === Available files check ===

# customer_messages_6269.txt exists: True
# eval_set_6095.csv exists: True
#----------------------------------------

# === Exercise 1: Vague prompt ===
# Bikes have been a staple of transportation and recreation for centuries. From humble beginnings as a mode of local travel to becoming a popular form of exercise and fun, bikes have come a long way. Here's a look at the world of bikes and their many wonders.

# **History of Bikes**

# The first bicycles were invented in the early 19th century, with the first known prototype emerging in France in 1817. The early bikes were called "draisine" or "dandy horses," and were essentially wooden bicycles with iron wheels. Over the years, the design and technology of bikes have evolved significantly, with the introduction of chain-driven gears, pneumatic tires, and other innovations that have made bikes more efficient, comfortable, and accessible to the masses.

# **Types of Bikes**

# There are many types of bikes, each designed for a specific purpose. Some of the most popular types include:

# * **Road Bikes**: Designed for speed and efficiency, road bikes are perfect for long-distance riding on paved roads.
# * **Mountain Bikes**: Built for rugged terrain, mountain bikes have sturdy frames, wide tires, and suspension systems to handle challenging trails.* **Commuter Bikes**: Practical and versatile, commuter bikes are designed for daily riding to work or school, often featuring fenders, lights, and racks for carrying gear.
# * **Hybrid Bikes**: A mix of road and mountain bikes, hybrid bikes offer a comfortable ride on paved roads and occasional trail riding.
# * **Cruiser Bikes**: Designed for leisurely rides, cruiser bikes have a relaxed, laid-back vibe and are perfect for beachside or park rides.

# **Bike Culture**

# Bikes have a unique culture that is both functional and social. Bike enthusiasts often gather at bike shops, parks, or online forums to share tips, tricks, and stories of their adventures. Bike communities are known for their camaraderie and support, with many riders sharing their passion for the environment, health, and freedom.

# **Benefits of Biking**

# Biking is a low-cost, eco-friendly, and physically active mode of transportation that offers numerous benefits. Some of the most significant advantages of biking include:

# * **Environmental Benefits**: Biking produces no emissions, reducing greenhouse gas emissions and air pollution.
# * **Physical Health**: Regular biking can improve cardiovascular health, build strong muscles, and boost mental well-being.
# * **Cost-Effective**: Biking is a zero-emission mode of transportation that saves money on fuel, parking, and vehicle maintenance.
# * **Mental Well-being**: The fresh air, exercise, and sense of freedom that biking provides can boost mood, reduce stress, and improve overall mental health.

# **The Future of Bikes**

# As technology continues to advance, bikes are becoming more efficient, comfortable, and accessible than ever. Some of the latest trends in bike technology include:

# * **Electric Bikes**: With the introduction of electric motors, bikes are becoming more powerful and convenient, making them ideal for long-distance riding or hilly terrain.
# * **Smart Bikes**: With features like GPS, sensors, and connectivity, smart bikes are becoming more intelligent and user-friendly.
# * **Sustainable Materials**: Bike manufacturers are increasingly using eco-friendly materials and sustainable production methods to reduce the environmental impact of their products.

# In conclusion, bikes are more than just a mode of transportation – they're a way of life. Whether you're a seasoned cyclist or just starting out, bikes offer a unique combination of freedom, exercise, and environmental benefits that make them an essential part of our daily lives.

# === Exercise 1: Specific prompt ===
# Here are three short, practical tips for beginners buying their first commuter bike:

# 1. Consider your height when choosing a frame size to ensure you can stand over the bike with both feet flat on the ground, as this will make getting on and off the bike much easier.
# 2. Make sure to perform a brake check, where you press both brakes at the same time, to test the bike's stopping power and ensure you have confidence in its ability to slow you down safely.
# 3. Invest in basic lighting, such as a front and rear LED light or a reflector, to increase your visibility to other road users, especially during early morning or evening commutes when visibility is limited.


#  LAB2: Exercise 2:

# The system prompt. 
#  Ask 'Can I rent a bike for my 10-year-old?' without a system prompt, 
# then with system="You are a friendly support agent for Brightline Bikes, a bike rental shop. 
# Answer in at most 2 sentences.". What changes?
#   Expected: With the system prompt the answer is short, friendly and written as the shop. 
#             But the facts (prices, rules) may still be invented: the model doesn't know the shop.


# LAB2: Exercise 3:

# Give the model the facts. 
#  Read brightline/rental_prices.txt into a string. 
# Put it in the prompt between ### markers, and ask how much an e-bike costs for 3 days. 
# Check the answer yourself with the price list.
#       Expected: The right answer is 3 × 35 = 105 euro, minus 15 % = 89.25 euro. 
#                 Small models often forget the discount: check every number.


# LAB2: Exercise 4:

# Output format. With the same price list, ask for: 
#   a) the four bike types as a bullet list, 
#   b) a Markdown table with bike type and price per day, 
#   c) only the cheapest bike type, one word.
# Expected: A bullet list, a table and one word: 'Kids' (kids bike, 8 euro).


# LAB2: Exercise 5:

# Few-shot. Read customer_messages.txt and split it on '---'. Ask the model to classify each
# message as booking, repair, complaint, damage or other: first zero-shot (only the instruction),
# then few-shot with three examples in the prompt. Compare.
# Expected: 8 messages. Zero-shot answers are often longer or use other words. Few-shot answers
# follow the examples: one word from the list.


# LAB2: Exercise 6:

# Step by step. Ask: 'A member rents 2 e-bikes for 4 days. What is the total price?' together with the
# price list and membership.txt. First ask for only the number, then ask the model to calculate step
# by step. Then calculate the right answer in Python.
# Expected: Python gives 214.2 euro (2 × 35 × 4 = 280, minus 15 % = 238, minus 10 % for
# members = 214.2). Step by step is more often right, but still check it: models are bad at
# arithmetic.


# LAB2: Exercise 7:

# Say what to do, not only what not to do. Ask for an explanation of how e-bike batteries work, first
# with 'Don't use technical words.', then with 'Use words a 12-year-old understands, and compare
# the battery to something from everyday life.'.
# Expected: The positive instruction usually works better: the model knows what to aim for.

# LAB2: Exercise 8:

# Iterate. Write a prompt for a product text about the cargo bike: exactly 3 sentences, it must
# mention the price (45 euro per day) and that it fits two children. Improve the prompt at least three
# times. Keep every version in a comment and write what you changed.
# Expected: The last version gives 3 sentences with the price and the two children. Your versions
# will differ; what matters is the log.


# LAB2: Exercise 9 · written answer:

# Rewrite this bad prompt with the checklist from the slides (role, task, context, format, examples,
# constraints): 'help me with an email to a customer'.


# LAB2: Exercise 10 (challenge):

# Write a system prompt that makes the model ask a follow-up question when important
# information is missing, instead of guessing. Test it with 'I want to rent a bike.' and with 'I want to
# rent a city bike for 2 days from Monday.'
# Expected: First: a question about bike type, days or date. Second: a confirmation, no question.
