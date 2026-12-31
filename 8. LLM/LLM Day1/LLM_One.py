# Exercises: First steps with a language model

# Write all exercises in one .py file, in order: later exercises use code from earlier ones. 
# Don't call the file ollama.py. 
# Files you need in the same folder as your .py file: None. 
# A language model never gives exactly the same answer twice, 
# so 'Expected' describes what a good result looks like.


#The header (at the top of your file):

import ollama
MODEL = "llama3.2"

# Exercise 1:
# Install Ollama with the install guide. 
# In the terminal, run ollama pull llama3.2, then ollama run llama3.2. 
# Ask the model three questions of your own. 
# Type /bye to quit. 
# Then run pip install ollama.
#     Expected: The model answers in the terminal. ollama list shows llama3.2.


# Exercise 1: Run in terminal before running this script:
# ollama pull llama3.2

# Output 1.1:
# pulling manifest 
# pulling dde5aa3fc5ff: 100% ▕█████████████████████████████████████████████████████████████▏ 2.0 GB                         
# pulling 966de95ca8a6: 100% ▕█████████████████████████████████████████████████████████████▏ 1.4 KB                         
# pulling fcc5a6bec9da: 100% ▕█████████████████████████████████████████████████████████████▏ 7.7 KB                         
# pulling a70ff7e570d9: 100% ▕█████████████████████████████████████████████████████████████▏ 6.0 KB                         
# pulling 56bb8bd477a5: 100% ▕█████████████████████████████████████████████████████████████▏   96 B                         
# pulling 34bb5ab01051: 100% ▕█████████████████████████████████████████████████████████████▏  561 B                         
# verifying sha256 digest 
# writing manifest 
# removing unused layers 
# success 

# ollama run llama3.2   (ask three questions, then type /bye)

# 1.2.1: Questions/answers in the outpt >>> What is a token in an LLM?

# In a Large Language Model (LLM), a token is the basic unit of text representation. 
# It is a single character or symbol that is used to represent a word, 
# character, or subword in the model's input or output.

# In the context of LLMs, tokens are often used to represent the input text 
# as a sequence of discrete units, which can be processed by the model. 
# Each token can have a unique identifier, such as an integer or a string, 
# that represents its position in the sequence.

# Tokens can be categorized into several types:

# 1. **Word tokens**: These are the standard words that make up the input text. 
#       Each word is represented by a unique token ID.
# 2. **Subword tokens**: These are smaller units within words, such as word pieces or subwords. 
#       They are used to represent words that have multiple possible word representations.
# 3. **Character tokens**: These are individual characters that make up the input text.
# 4. **Special tokens**: These are tokens that have a specific meaning, such as:
#       * **[CLS]** (classifier label): used as a classification token to identify the start of the input sequence.
#       * **[SEP]** (separator): used to separate the input sequence from the output sequence.
#       * **[UNK]** (unknown): used to represent unknown or out-of-vocabulary words.
#       * **[PAD]** (pad token): used to pad the input sequence to a fixed length.

# The use of tokens allows LLMs to process text sequences in a more efficient and flexible way, 
# enabling them to handle a wide range of natural language processing tasks.
# ----------------------------------------------------------------------------

# 1.2.2: Questions/answers in the outpt >>> What is LLM in a 3 short sentence?

# A Large Language Model (LLM) is a type of artificial intelligence that is trained on vast 
# amounts of text data to generate human-like language. 
# It uses complex algorithms and machine learning techniques to process and understand natural language. 
# LLMs are used in various applications, including language translation, text summarization, and chatbots.
#------------------------------------------------------------------------------------------------------

# 1.2.3: Questions/answers in the outpt >>> Summarize Python in one sentence.

# Python is a high-level, interpreted programming language that is widely used for web development, 
# data analysis, machine learning, and other applications due to its simplicity, 
# readability, and versatility.
# -------------------------------------------------------------------------------

# # pip install ollama

# Done - Output:

# Requirement already satisfied: ollama in C:\Users\Dell\AppData\Local\Programs\Python\Python312\Lib\site-packages (0.6.5)
# Requirement already satisfied: httpx>=0.27 in C:\Users\Dell\AppData\Local\Programs\Python\Python312\Lib\site-packages (from ollama) (0.28.1)
#...

# Verify with: ollama list

# Output: 

# NAME                       ID              SIZE      MODIFIED       
# llama3.2:latest            a80c4f17acd5    2.0 GB    15 minutes ago    
# nomic-embed-text:latest    0a109f422b47    274 MB    6 hours ago 
#------------------------------------------------



# Exercise 2
# Your first Python call. Create lab.py, paste the header, and send the question 'Explain what a large
# language model is in two sentences.' with ollama.chat. Print response.message.content.
# Expected: A short explanation. The first call can take a few seconds while the model loads.


prompt = "Explain what a large language model is in two sentences."
response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user", "content": prompt}],
)

answer = response.message.content
# print("Answer:")
# print(answer)

# Output 2 - First Python call: 

# Answer:
# A large language model is a type of artificial intelligence (AI) 
# designed to process and generate human-like language, 
# using complex algorithms and massive amounts of data to learn patterns 
# and relationships within language. These models can be trained on vast amounts of text
#  data and can generate responses to a wide range of questions and topics, 
# often with a level of nuance and understanding that was previously thought 
# to be exclusive to humans.
#---------------------------------------------------------------------------



# Exercise 3

# Tokens: the response also tells you how many tokens were used. 
# Print response.prompt_eval_count (tokens in your prompt) and response.eval_count 
# (tokens in the  answer). Count the words in the answer with len(text.split()). 
# About how many tokens per word?
#     Expected: Roughly 1.3 tokens per English word. The prompt count is bigger than your question:
#     the model's chat template adds tokens.


prompt_tokens = response.prompt_eval_count
answer_tokens = response.eval_count
word_count = len(answer.split())
tokens_per_word = answer_tokens / word_count if word_count else 0.0

# print("\nToken stats:")
# print(f"Prompt tokens: {prompt_tokens}")
# print(f"Answer tokens: {answer_tokens}")
# print(f"Words: {word_count}")
# print(f"Tokens per word: {tokens_per_word:.2f}")


# Output 3 - Token counts and tokens-per-word ratio:

# Token stats:
# Prompt tokens: 37
# Answer tokens: 82
# Words: 73
# Tokens per word: 1.12
#-----------------------



# Exercise 4

# Write a function ask(prompt, temperature=0.7) that sends a prompt and returns only the answer
# text. Pass the temperature with options={"temperature": temperature}. Test it.
# Expected: A greeting in three languages. You will use ask() in the rest of the lab.

def ask(prompt, temperature=0.7):
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": temperature},
    )
    return response.message.content


# print("\n=== Exercise 4: Test ask() ===")
# print(ask("Say hello in three languages."))

# Output 4: 


# === Exercise 4: Test ask() ===
# Here are "hello" in three languages:

# 1. English: Hello
# 2. Spanish: Hola
# 3. French: Bonjour
#--------------------------------------



# Exercise 5

# Temperature. Ask 'Suggest one name for a new bike shop. Answer with the name only.' three
# times with temperature 0, and three times with temperature 1.5. What do you notice?
# Expected: Temperature 0: the same name (or almost) every time. Temperature 1.5: different,
# sometimes strange names.

bike_prompt = "Suggest one name for a new bike shop. Answer with the name only."

# print("\n=== Exercise 5: Temperature 0 ===")
# for run in range(1, 4):
#     print(f"Run {run}: {ask(bike_prompt, temperature=0)}")

# print("\n=== Exercise 5: Temperature 1.5 ===")
# for run in range(1, 4):
#     print(f"Run {run}: {ask(bike_prompt, temperature=1.5)}")

# Output 5: 

# === Exercise 5: Temperature 0 ===
# Run 1: Pedal & Co.
# Run 2: Pedal & Co.
# Run 3: Pedal & Co.

# === Exercise 5: Temperature 1.5 ===
# Run 1: Pedalcraft Co.
# Run 2: Pedal & Co.
# Run 3: Pedal & Co.
#----------------------------


# Exercise 6

# Does the model remember? 
# Call ask('My name is Alex.') and then ask('What is my name?').
# Explain the answer.
# Expected: The model doesn't know the name: every call is separate. The model has no memory
# model doesn't know the name: every call is separate. The model has no memory
# between calls.

# print("\n=== Exercise 6: Memory check ===")
# print("Intro:", ask("My name is Alex."))
# print("Name:", ask("What is my name?"))

# Output 6:

# === Exercise 6: Memory check ===
# Intro: Hi Alex! It's nice to meet you. Is there something I can help you with, or would you like to chat for a bit?
# Name: I don't know your name. I'm a large language model, I don't have any information about you, 
# and our conversation just started. I'm here to help answer your questions and provide information, 
# but I don't have any personal knowledge about you. 
# Would you like to tell me your name?


# Output 6  - Extra Explanation: 
# 
# In summary, the Exercise 6 implementation behaves as intended: 
# the model's response confirms that individual API calls carry no shared state and start fresh each time. 
# It means that the response confirms every API call starts from zero context.

# If we try to make a relation between these two questions, 
# we can pass conversation history so the model "remembers":

messages = [
    {"role": "user", "content": "My name is Alex."},
    {"role": "assistant", "content": "Hi Alex! It's nice to meet you."},
    {"role": "user", "content": "What is my name?"},
]

response = ollama.chat(model=MODEL, messages=messages)
# print(response.message.content)

# Output in this case is: "Your name is Alex."
#-----------------------------------------------



# Exercise 7

# Knowledge cutoff. Ask 'What is the newest version of Python you know about?' and 
# 'What happened in the news yesterday?'. 
# Do the answers make sense? Why?
#   Expected: The model names an old Python version, and either says it can't know the news or
#             makes something up. It only knows its training data, which ends at a fixed date.


# print("\n=== Exercise 7: Knowledge cutoff ===")
# python_version_reply = ask("What is the newest version of Python you know about?")
# news_reply = ask("What happened in the news yesterday?")
# print("Python version:", python_version_reply)
# print("Yesterday's news:", news_reply)

# Output 7:

# === Exercise 7: Knowledge cutoff ===
# Python version: As of my knowledge cutoff in December 2023, the newest version of Python is Python 3.11.0, 
# which was released on December 1, 2022. This version includes several new features, improvements, and bug fixes.

# Some of the notable features in Python 3.11.0 include:

# 1. **Improved Unicode support**: Python 3.11.0 includes improved support for Unicode characters, 
#      including a new way to represent and manipulate Unicode strings.
# 2. **New syntax for absolute imports**: Python 3.11.0 introduces a new syntax for absolute imports, 
#      making it easier to import modules from different packages.
# 3. **Improved type hints**: Python 3.11.0 includes improved type hints, including support 
#      for more advanced types like "Union" and "Optional".
# 4. **New features in the `math` module**: Python 3.11.0 includes new features in the `math` module, 
#      such as support for fractional arithmetic and improved calculations for square roots.
# 5. **Improved error messages**: Python 3.11.0 includes improved error messages, 
#      making it easier to diagnose and fix errors.

# It's worth noting that Python 3.11.0 is currently the latest stable version of Python, 
# and it's recommended to use it for new projects. 
# However, it's always a good idea to check for newer versions and updates, 
# as Python is an actively maintained language and new features are added regularly.

# It's also worth mentioning that Python 3.12.0 is currently in development, and it's expected to be released in 2023.
# Yesterday's news: I'm not capable of providing real-time news updates or access to current events. 
# My training data is cut off at December 2023, and I don't have the ability to browse the internet or access current news.

# However, I can suggest some ways for you to find out what happened in the news yesterday:

# 1. Check online news websites: 
#      You can visit websites like BBC, CNN, Al Jazeera, or The New York Times to get the latest news updates.
# 2. Use a news aggregator app: 
#      Apps like Google News or Apple News can help you stay up-to-date with the latest news from various sources.
# 3. Tune into news radio or TV: 
#      You can listen to news radio or watch news channels to get the latest updates.
# 4. Follow news on social media: 
#      Many news organizations and journalists share updates on social media platforms like Twitter, Facebook, and Instagram.

# Please let me know if there's anything specific you'd like to know or discuss, and I'll do my best to help!
#------------------------------------------- End exercise 7 -----------------------------------------------------------------


# Exercise 8 - Letters and tokens. 

# Ask 'How many times does the letter r appear in the word strawberry?' a few times. 
# Then count it with Python: 'strawberry'.count('r').
# Why might the model get this wrong?
#   Expected: Python says 3. Small models are often wrong, because the model sees tokens 
#             (pieces of words), not single letters.

# print("\n=== Exercise 8: Letter count in 'strawberry' ===")
# strawberry_prompt = "How many times does the letter r appear in the word strawberry?"
# for run in range(1, 4):
#     print(f"Model run {run}: {ask(strawberry_prompt)}")

# actual_r_count = "strawberry".count("r")
# print(f"Python count('r'): {actual_r_count}")

# Output 8:

# === Exercise 8: Letter count in 'strawberry' ===
# Model run 1: The letter "r" appears three times in the word "strawberry".
# Model run 2: The letter "r" appears three times in the word "strawberry".
# Model run 3: The letter "r" appears three times in the word "strawberry".
# Python count('r'): 3
#------------------------------------------------------------------------



# Exercise 9 · written answer

# Explain to a friend who doesn't code how a chatbot writes its answer. 
# Use the words token, next token, training and temperature. 
# Four or five sentences.

exercise_9_explanation = (
    "Think of a chatbot like an autocomplete tool that has been through massive training "
    "on text, where it learned patterns of language rather than looking things up in a database. "
    "It does not read whole words or letters the way we do; Instead, it breaks text into small "
    "chunks called a token. Every time it replies, it guesses the most likely next token, adds it "
    "to the sentence, and repeats until the answer is finished. Finally, a setting called "
    "temperature controls how bold those guesses are—low means safe and predictable, while high "
    "makes it more creative and more likely to slip up."
)
# print("\n=== Exercise 9: Explanation ===")
# print(exercise_9_explanation)


# Output 9:

# === Exercise 9: Explanation ===
# Think of a chatbot like an autocomplete tool that has been through massive training on text, 
# where it learned patterns of language rather than looking things up in a database. 
# It does not read whole words or letters the way we do; 
# Instead, it breaks text into small chunks called a token. 
# Every time it replies, it guesses the most likely next token,
# adds it to the sentence, and repeats until the answer is finished. 
# Finally, a setting called temperature controls how bold those guesses are—low means safe and predictable, 
# while high makes it more creative and more likely to slip up.
#-------------------------------------------------------------------------------------------------------




# Exercise 10 (challenge)

# Download the smaller model with ollama pull llama3.2:1b. Ask both models the same three
# questions, and time each answer with time.perf_counter(). Compare speed and quality.
# Expected: The 1b model is faster, but its answers are usually shorter and make more mistakes.

# Output för "ollama pull llama3.2:1b":

# pulling manifest 
# pulling 74701a8c35f6: 100% ▕█████████████████████████████████████████████████████████████████████████████████████████████████████▏ 1.3 GB                         
# pulling 966de95ca8a6: 100% ▕█████████████████████████████████████████████████████████████████████████████████████████████████████▏ 1.4 KB                         
# pulling fcc5a6bec9da: 100% ▕█████████████████████████████████████████████████████████████████████████████████████████████████████▏ 7.7 KB                         
# pulling a70ff7e570d9: 100% ▕█████████████████████████████████████████████████████████████████████████████████████████████████████▏ 6.0 KB                         
# pulling 4f659a1e86d7: 100% ▕█████████████████████████████████████████████████████████████████████████████████████████████████████▏  485 B                         
# verifying sha256 digest 
# writing manifest 
# success 


# ollama list :
# Output: 
# llama3.2:1b                baf6a787fdff    1.3 GB    11 hours ago    
# llama3.2:latest            a80c4f17acd5    2.0 GB    12 hours ago    
# nomic-embed-text:latest    0a109f422b47    274 MB    18 hours ago  


import time

# Exercise 10 (challenge): Compare llama3.2 vs llama3.2:1b speed and quality
SMALL_MODEL = "llama3.2:1b"
models = [MODEL, SMALL_MODEL]

questions = [
    "Explain the difference between a list and a tuple in Python in two sentences.",
    "How many times does the letter r appear in the word strawberry?",
    "Give me three practical tips for debugging code.",
]


def ask_timed(model_name, prompt, temperature=0.0):
    start = time.perf_counter()
    response = ollama.chat(
        model=model_name,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": temperature},
    )
    elapsed = time.perf_counter() - start
    return response.message.content, elapsed


# Warm up each model once so model loading time does not skew the first question
for model_name in models:
    ask_timed(model_name, "Say ok.")

print("\n=== Exercise 10: Model comparison ===")
for i, question in enumerate(questions, start=1):
    print(f"\n--- Question {i}: {question} ---")
    for model_name in models:
        answer, duration = ask_timed(model_name, question, temperature=0.0)
        print(f"[{model_name}] ({duration:.2f}s): {answer}")

# Output 10:

# === Exercise 10: Model comparison ===

# --- Question 1: Explain the difference between a list and a tuple in Python in two sentences. ---
# [llama3.2] (19.09s): In Python, a list is a collection of items that can be modified after creation, whereas a tuple is an immutable collection of items that cannot be changed once created. This fundamental difference in mutability is the primary distinction between lists and tuples, with lists being more versatile but also potentially more error-prone, and tuples being more predictable but less flexible.
# [llama3.2:1b] (10.72s): In Python, a list is a mutable, ordered collection of items that can be changed after creation, while a tuple is an immutable, ordered collection of items that cannot be changed after creation. This means that lists can be modified in place, whereas tuples are created with a fixed, unchangeable set of values.

# --- Question 2: How many times does the letter r appear in the word strawberry? ---
# [llama3.2] (4.33s): The letter "r" appears twice in the word "strawberry".
# [llama3.2:1b] (3.11s): The letter "r" appears twice in the word "strawberry".

# --- Question 3: Give me three practical tips for debugging code. ---
# [llama3.2] (100.58s): Here are three practical tips for debugging code:

# 1. **Use a Debugger**: A debugger is a powerful tool that allows you to step through your code line by line, examining variables and expressions at each step. This can help you identify where your code is going wrong. Most programming languages have a built-in debugger, or you can use a third-party tool like Visual Studio Code's built-in debugger.

# Some common debugger features include:

# * Stepping through code: Run your code one line at a time, examining variables and expressions at each step.
# * Variable inspection: Examine the values of variables at each step.
# * Breakpoints: Set a breakpoint at a specific line of code, and the debugger will pause execution when it reaches that line.

# 2. **Use Print Statements or Logging**: Print statements or logging can help you understand what's happening in your code. By adding print statements or logging statements, you can see the values of variables at different points in your code, which can help you identify where things are going wrong.

# For example, if you're trying to debug a loop that's not iterating correctly, you might add a print statement inside the loop to see what the loop variable is at each iteration.

# 3. **Use a Debugging Print Statement Pattern**: There's a common debugging print statement pattern that can help you identify where your code is going wrong. The pattern looks like this:

# ```python
# if some_condition:
#     print(f"Entering {some_function_name}")
#     # code that might be causing the problem
#     print(f"Exiting {some_function_name}")
# else:
#     print(f"Skipping {some_function_name}")
# ```

# This pattern helps you identify where your code is entering and exiting different functions or blocks of code, which can help you understand what's happening and where things might be going wrong.


# 1. **Use a debugger**: A debugger is a tool that allows you to step through your code line by line, examine variables, and set breakpoints to pause execution at specific points. Popular debuggers include Visual Studio, Xcode, and gdb. Use a debugger to identify issues, such as infinite loops, incorrect calculations, or unexpected behavior.

# 2. **Write unit tests**: Unit tests are small, isolated functions that verify specific code paths. By writing unit tests, you can ensure that individual components of your code are working correctly and catch bugs early in the development process. Use a testing framework like JUnit or PyUnit to write and run unit tests.

# 3. **Use logging and print statements**: Logging and print statements can help you understand what's happening in your code and identify issues. Use logging libraries like Python's built-in logging module or third-party libraries like Log4j or Logback. Print statements can also help you understand the flow of your code and identify issues. For example, you can use print statements to log the values of variables or print out the results of calculations.

# By following these tips, you can improve your debugging skills and catch bugs earlier in the development process.




