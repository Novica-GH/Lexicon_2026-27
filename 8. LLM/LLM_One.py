# Exercises: First steps with a language model

# Write all exercises in one .py file, in order: later exercises use code from earlier ones. Don't call
# the file ollama.py. Files you need in the same folder as your .py file: None. A language model
# never gives exactly the same answer twice, so 'Expected' describes what a good result looks like.


#The header (at the top of your file):

import ollama
MODEL = "llama3.2"

# Exercise 1
# Install Ollama with the install guide. In the terminal, run ollama pull llama3.2, then ollama run
# llama3.2. Ask the model three questions of your own. Type /bye to quit. Then run pip install
# ollama.
#     Expected: The model answers in the terminal. ollama list shows llama3.2.


# Exercise 1: Run in terminal before running this script:
#   ollama pull llama3.2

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

#   ollama run llama3.2   (ask three questions, then type /bye)

# Output 1.2:
# 
# 
#  
#   pip install ollama

# Output: ...

# Requirement already satisfied: ollama in C:\Users\Dell\AppData\Local\Programs\Python\Python312\Lib\site-packages (0.6.5)
# Requirement already satisfied: httpx>=0.27 in C:\Users\Dell\AppData\Local\Programs\Python\Python312\Lib\site-packages (from ollama) (0.28.1)


# Verify with: ollama list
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
print("Answer:")
print(answer)

# Output 3.1 : 

# Answer:
# A large language model is a type of artificial intelligence (AI) 
# designed to process and generate human-like language, 
# using complex algorithms and massive amounts of data to learn patterns 
# and relationships within language. These models can be trained on vast amounts of text
#  data and can generate responses to a wide range of questions and topics, 
# often with a level of nuance and understanding that was previously thought 
# to be exclusive to humans.

# Output 3.2:

# Token stats:
# Prompt tokens: 37
# Answer tokens: 82
# Words: 73
# Tokens per word: 1.12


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

print("\nToken stats:")
print(f"Prompt tokens: {prompt_tokens}")
print(f"Answer tokens: {answer_tokens}")
print(f"Words: {word_count}")
print(f"Tokens per word: {tokens_per_word:.2f}")

# Exercise 4
# Write a function ask(prompt, temperature=0.7) that sends a prompt and returns only the answer
# text. Pass the temperature with options={"temperature": temperature}. Test it.
# Expected: A greeting in three languages. You will use ask() in the rest of the lab.


# Exercise 5
# Temperature. Ask 'Suggest one name for a new bike shop. Answer with the name only.' three
# times with temperature 0, and three times with temperature 1.5. What do you notice?
# Expected: Temperature 0: the same name (or almost) every time. Temperature 1.5: different,
# sometimes strange names.


# Exercise 6
# Does the model remember? Call ask('My name is Alex.') and then ask('What is my name?').
# Explain the answer.
# Expected: The model doesn't know the name: every call is separate. The model has no memory
# model doesn't know the name: every call is separate. The model has no memory
# between calls.


# Exercise 7
# Knowledge cutoff. Ask 'What is the newest version of Python you know about?' and 'What
# happened in the news yesterday?'. Do the answers make sense? Why?
# Expected: The model names an old Python version, and either says it can't know the news or
# makes something up. It only knows its training data, which ends at a fixed date.


# Exercise 8
# Letters and tokens. Ask 'How many times does the letter r appear in the word strawberry?' a few
# times. Then count it with Python: 'strawberry'.count('r'). Why might the model get this wrong?
# Expected: Python says 3. Small models are often wrong, because the model sees tokens (pieces
# of words), not single letters.


# Exercise 9 · written answer
# Explain to a friend who doesn't code how a chatbot writes its answer. Use the words token, next
# token, training and temperature. Four or five sentences.


# Exercise 10 (challenge)
# Download the smaller model with ollama pull llama3.2:1b. Ask both models the same three
# questions, and time each answer with time.perf_counter(). Compare speed and quality.
# Expected: The 1b model is faster, but its answers are usually shorter and make more mistakes.






