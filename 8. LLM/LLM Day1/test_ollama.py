# import ollama

# r = ollama.chat(model="llama3.2", messages=[{"role": "user", "content": "Say hello!"}])
# print(r.message.content)

import ollama

stream = ollama.chat(
    model="llama3.2",
    messages=[{"role": "user", "content": "Say hello!"}],
    stream=True,
)
for chunk in stream:
    print(chunk["message"]["content"], end="", flush=True)