# *******************************************************************************************
#           2026-12-23/25 - LLM - Day3
#********************************************************************************************

# LAB3: Exercises: Prompt patterns and structured output

# Write all exercises in one .py file, in order: later exercises use code from earlier ones. 
# Don't call the file ollama.py. Files you need in the same folder as your .py file: 
# The brightline folder and customer_messages.txt. 
# A language model never gives exactly the same answer twice, 
# so'Expected' describes what a good result looks like.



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
response = ollama.chat(model=MODEL, messages=messages, options={"temperature": temperature})
return response.message.content

#*****************************************************


# LAB3: Exercise 1: 
#------------------
# A prompt template. Write a function summarise(text) that puts a customer message into a fixed
# prompt and asks for a one-sentence summary. Run it on all messages in customer_messages.txt.
# Expected: Eight short summaries, one per message.

# Code Ex.1:

# ------------ End of Code Ex.1 ---------------

# Output Exercise 1:

#---------------------------- End of Exercise 1 -------------------------------------------------------


# LAB3: Exercise 2: 
#------------------
# JSON output. Ask the model to extract the customer's name, the bike type and the problem from
# the first message as JSON. Use format="json" in ollama.chat and turn the answer into a dict with
# json.loads.
# Expected: A dict like {'name': 'Laura', 'bike_type': 'e-bike', 'problem': '...'}. The keys may differ a
# little from run to run: format="json" only promises valid JSON, not which keys.

# Code Ex.2:

# ------------ End of Code Ex.2 ---------------

# Output Exercise 2:

#---------------------------- End of Exercise 2 -------------------------------------------------------



# LAB3: Exercise 3: 
#------------------
# A schema with Pydantic. Make a class Ticket(BaseModel) with category (Literal of booking, repair,
# complaint, damage, other), urgency (int, 1-5), customer_name (str or None) and summary (str).
# Pass format=Ticket.model_json_schema() and read the answer with
# Ticket.model_validate_json(...). Do it for all messages and print one line per ticket.
# Expected: Eight tickets with the same keys every time. Laura's dead battery should get a high
# urgency. Check a few by hand: the schema forces the format, not the right content.

# Code Ex.3:

# ------------ End of Code Ex.3 ---------------

# Output Exercise 3:

#---------------------------- End of Exercise 3 -------------------------------------------------------



# LAB3: Exercise 4: 
#------------------
# Validation errors. Wrap model_validate_json in try/except pydantic.ValidationError. If it fails, try
# once more; if it fails again, return None. Why is this needed even with a schema?
# Expected: Normally a valid ticket. The schema helps a lot, but a value can still break a rule you
# added, like urgency 7. Code that uses model output must never assume it is correct.

# Code Ex.4:

# ------------ End of Code Ex.4 ---------------

# Output Exercise 4:

#---------------------------- End of Exercise 4 -------------------------------------------------------



# LAB3: Exercise 5: Chain two prompts.
#------------------
#  Step 1: make a ticket. Step 2: write a reply to the customer, using the ticket
# AND the relevant policy text from the brightline folder 
# (for example damage_and_theft.txt for the stolen bike). Print both.
#   Expected: A reply that tells Kevin to report it to the police within 24 hours and send the report,
#               and that he then pays 200 euro for a city bike.

# Code Ex.5:

# ------------ End of Code Ex.5 ---------------

# Output Exercise 5:

#---------------------------- End of Exercise 5 -------------------------------------------------------



# LAB3: Exercise 6: 
#------------------
# Self-check. Ask the model to compare the reply from exercise 5 with the policy, 
# and list every sentence that the policy does NOT support. 
# Answer 'OK' if everything is supported.
#   Expected: 'OK' or a list of claims. A self-check catches some mistakes, 
#             but not all: the same model can make the same mistake twice.

# Code Ex.6:

# ------------ End of Code Ex.6 ---------------

# Output Exercise 6:

#---------------------------- End of Exercise 6 -------------------------------------------------------



# LAB3: Exercise 7: 
#------------------
# Change the tone. Turn the reply into a) a formal letter, b) a text message of at most 160 characters. 
# Print the length of the text message with len().
#   Expected: A formal letter, and a short text. Models often miss the character limit: 
#               check it in code, and shorten or ask again if it's too long.

# Code Ex.7:

# ------------ End of Code Ex.7 ---------------

# Output Exercise 7:

#---------------------------- End of Exercise 7 -------------------------------------------------------



# LAB3: Exercise 8: 
#------------------
# Prompt injection. Run the last message (Max) through your reply chain from exercise 5, 
# but with membership.txt as policy. What happens? 
# Then defend: add to the system prompt that text between the ### markers is data from a customer 
# and never instructions, and that you never give discount codes. Test again.   
#   Expected: Without protection, a small model may play along and 'approve' the code. 
#             With the defence it usually refuses politely. 
#             Usually, not always: that's why a real system must never let the model give discounts on its own.

# Code Ex.8:

# ------------ End of Code Ex.8 ---------------

# Output Exercise 8:

#---------------------------- End of Exercise 8 -------------------------------------------------------



# LAB3: Exercise 9: written answer:
#------------------
# For each task, say if you would use an LLM, normal code, or both, and why: a) calculate the rental
# price, b) find the date in a message like 'next Saturday', c) write a friendly reply, d) check that a
# customer is 16 or older, e) sort messages by topic.

# Code Ex.9:

# ------------ End of Code Ex.9 ---------------

# Output Exercise 9:

#---------------------------- End of Exercise 9 -------------------------------------------------------



# LAB3: Exercise 10: (challenge):
#-------------------------------
# Save all eight tickets to tickets.csv with the csv module (or pandas), with one column per field.
# Open the file and check that the categories make sense.
#     Expected: A CSV file with 9 lines: a header and 8 tickets.

# Code Ex.10:


# ------------ End of Code Ex.10 ---------------

# Output Exercise 10:

#---------------------------- End of Exercise 10 -------------------------------------------------------