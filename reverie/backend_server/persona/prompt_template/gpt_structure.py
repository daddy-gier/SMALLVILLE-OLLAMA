"""
Author: Joon Sung Park (joonspk@stanford.edu)
Patched by Steve/Lee Gier — routes all LLM calls to local Ollama instead of OpenAI.
Model: gemma3:27b via Ollama OpenAI-compatible endpoint at http://localhost:11434/v1
"""
import json
import random
import openai
import time
import requests

from utils import *

# ─── Route to local Ollama (OpenAI-compatible endpoint) ───────────────────────
openai.api_key = "ollama"               # Ollama ignores the key but needs a value
openai.api_base = "http://localhost:11434/v1"  # Ollama OpenAI-compat endpoint

OLLAMA_MODEL = "mistral:latest"         # Fast. Change to "gemma3:27b" for higher quality (much slower)
OLLAMA_BASE  = "http://localhost:11434"

def temp_sleep(seconds=0.05):
  time.sleep(seconds)


def ChatGPT_single_request(prompt):
  temp_sleep()
  completion = openai.ChatCompletion.create(
    model=OLLAMA_MODEL,
    messages=[{"role": "user", "content": prompt}]
  )
  return completion["choices"][0]["message"]["content"]


# ============================================================================
# #####################[SECTION 1: CHATGPT-3 STRUCTURE] ######################
# ============================================================================

def GPT4_request(prompt):
  temp_sleep()
  try:
    completion = openai.ChatCompletion.create(
      model=OLLAMA_MODEL,
      messages=[{"role": "user", "content": prompt}]
    )
    return completion["choices"][0]["message"]["content"]
  except Exception as e:
    print(f"Ollama ERROR (GPT4_request): {e}")
    return "ERROR"


def ChatGPT_request(prompt):
  try:
    completion = openai.ChatCompletion.create(
      model=OLLAMA_MODEL,
      messages=[{"role": "user", "content": prompt}]
    )
    return completion["choices"][0]["message"]["content"]
  except Exception as e:
    print(f"Ollama ERROR (ChatGPT_request): {e}")
    return "ERROR"


def GPT4_safe_generate_response(prompt,
                                   example_output,
                                   special_instruction,
                                   repeat=3,
                                   fail_safe_response="error",
                                   func_validate=None,
                                   func_clean_up=None,
                                   verbose=False):
  prompt = '"""\n' + prompt + '\n"""\n'
  prompt += f"Output the response to the prompt above in json. {special_instruction}\n"
  prompt += "Example output json:\n"
  prompt += '{"output": "' + str(example_output) + '"}'

  if verbose:
    print("PROMPT")
    print(prompt)

  for i in range(repeat):
    try:
      curr_gpt_response = GPT4_request(prompt).strip()
      end_index = curr_gpt_response.rfind('}') + 1
      curr_gpt_response = curr_gpt_response[:end_index]
      curr_gpt_response = json.loads(curr_gpt_response)["output"]
      if func_validate(curr_gpt_response, prompt=prompt):
        return func_clean_up(curr_gpt_response, prompt=prompt)
      if verbose:
        print(f"---- repeat {i}:", curr_gpt_response)
    except:
      pass
  return False


def ChatGPT_safe_generate_response(prompt,
                                   example_output,
                                   special_instruction,
                                   repeat=3,
                                   fail_safe_response="error",
                                   func_validate=None,
                                   func_clean_up=None,
                                   verbose=False):
  prompt = '"""\n' + prompt + '\n"""\n'
  prompt += f"Output the response to the prompt above in json. {special_instruction}\n"
  prompt += "Example output json:\n"
  prompt += '{"output": "' + str(example_output) + '"}'

  if verbose:
    print("PROMPT")
    print(prompt)

  for i in range(repeat):
    try:
      curr_gpt_response = ChatGPT_request(prompt).strip()
      end_index = curr_gpt_response.rfind('}') + 1
      curr_gpt_response = curr_gpt_response[:end_index]
      curr_gpt_response = json.loads(curr_gpt_response)["output"]
      if func_validate(curr_gpt_response, prompt=prompt):
        return func_clean_up(curr_gpt_response, prompt=prompt)
      if verbose:
        print(f"---- repeat {i}:", curr_gpt_response)
    except:
      pass
  return False


def ChatGPT_safe_generate_response_OLD(prompt,
                                   repeat=3,
                                   fail_safe_response="error",
                                   func_validate=None,
                                   func_clean_up=None,
                                   verbose=False):
  if verbose:
    print("PROMPT")
    print(prompt)

  for i in range(repeat):
    try:
      curr_gpt_response = ChatGPT_request(prompt).strip()
      if func_validate(curr_gpt_response, prompt=prompt):
        return func_clean_up(curr_gpt_response, prompt=prompt)
      if verbose:
        print(f"---- repeat {i}:", curr_gpt_response)
    except:
      pass
  print("FAIL SAFE TRIGGERED")
  return fail_safe_response


# ============================================================================
# ###################[SECTION 2: ORIGINAL GPT-3 STRUCTURE] ###################
# ============================================================================

def GPT_request(prompt, gpt_parameter):
  """Routes old GPT-3 completion calls to Ollama via chat endpoint."""
  temp_sleep()
  try:
    # Ollama doesn't support the old Completion API — use Chat instead
    completion = openai.ChatCompletion.create(
      model=OLLAMA_MODEL,
      messages=[{"role": "user", "content": prompt}],
      temperature=gpt_parameter.get("temperature", 0.7),
      max_tokens=gpt_parameter.get("max_tokens", 512),
    )
    return completion["choices"][0]["message"]["content"]
  except Exception as e:
    print(f"Ollama ERROR (GPT_request): {e}")
    return "TOKEN LIMIT EXCEEDED"


def generate_prompt(curr_input, prompt_lib_file):
  if type(curr_input) == type("string"):
    curr_input = [curr_input]
  curr_input = [str(i) for i in curr_input]

  f = open(prompt_lib_file, "r")
  prompt = f.read()
  f.close()
  for count, i in enumerate(curr_input):
    prompt = prompt.replace(f"!<INPUT {count}>!", i)
  if "<commentblockmarker>###</commentblockmarker>" in prompt:
    prompt = prompt.split("<commentblockmarker>###</commentblockmarker>")[1]
  return prompt.strip()


def safe_generate_response(prompt,
                           gpt_parameter,
                           repeat=5,
                           fail_safe_response="error",
                           func_validate=None,
                           func_clean_up=None,
                           verbose=False):
  if verbose:
    print(prompt)

  for i in range(repeat):
    curr_gpt_response = GPT_request(prompt, gpt_parameter)
    if func_validate(curr_gpt_response, prompt=prompt):
      return func_clean_up(curr_gpt_response, prompt=prompt)
    if verbose:
      print(f"---- repeat {i}:", curr_gpt_response)
  return fail_safe_response


def get_embedding(text, model="nomic-embed-text"):
  """Uses Ollama's native embedding endpoint (nomic-embed-text or mxbai-embed-large)."""
  text = text.replace("\n", " ")
  if not text:
    text = "this is blank"
  try:
    r = requests.post(f"{OLLAMA_BASE}/api/embeddings",
                      json={"model": model, "prompt": text},
                      timeout=30)
    r.raise_for_status()
    return r.json()["embedding"]
  except Exception as e:
    print(f"Embedding ERROR: {e} — returning zero vector")
    return [0.0] * 768  # fallback zero vector (nomic-embed-text is 768-dim)
