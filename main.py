import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from configs.system_prompt import system_prompt
from call_function import available_functions

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key is None:
    raise RuntimeError("api key not found")
client = genai.Client(api_key = api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User Prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

user_prompt = args.user_prompt

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

response = client.models.generate_content(
    model = 'gemini-2.5-flash',
    contents=messages,
    config=types.GenerateContentConfig
(
        tools = [available_functions], system_instruction=system_prompt
),
)
if response.usage_metadata is None:
    raise RuntimeError("usage_metadata is of type None")

prompt_tokens = response.usage_metadata.prompt_token_count
response_tokens = response.usage_metadata.candidates_token_count

def main():
    if args.verbose:
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {response_tokens}")
        if response.function_calls is not None:
            for function_call in response.function_calls:
                print(f"Calling function: {function_call.name}({function_call.args})")
        else:
            print(response.text)
    else:
        if response.function_calls is not None:
            for function_call in response.function_calls:
                print(f"Calling function: {function_call.name}({function_call.args})")
        else:
            print(response.text)


if __name__ == "__main__":
    main()
