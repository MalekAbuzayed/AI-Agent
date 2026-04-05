import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from configs.system_prompt import system_prompt
from call_function import available_functions, call_function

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
#old code
# Agent Call
# if we make this a method it returns a GenerateContentResponse which has .candidates[0].content
#response = client.models.generate_content(
#    model = 'gemini-2.5-flash',
#    contents=messages,
#    config=types.GenerateContentConfig
#(
#        tools = [available_functions], system_instruction=system_prompt
#),
#)
#if response.usage_metadata is None:
#    raise RuntimeError("usage_metadata is of type None")

#prompt_tokens = response.usage_metadata.prompt_token_count
#response_tokens = response.usage_metadata.candidates_token_count

# Agent Call Logic Ends

def main():
    for _ in range(20):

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
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        prompt_tokens = response.usage_metadata.prompt_token_count
        response_tokens = response.usage_metadata.candidates_token_count

        if args.verbose:
            print(f"User prompt: {user_prompt}")
            print(f"Prompt tokens: {prompt_tokens}")
            print(f"Response tokens: {response_tokens}")

    
        function_responses = []
        if response.function_calls:
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, args.verbose)
                if not function_call_result.parts:
                    raise Exception("types.Content.parts is empty")
                if function_call_result.parts[0].function_response is None:
                    raise Exception("FunctionResponse Object is None")
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("function result is None")
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
                function_responses.append(function_call_result.parts[0])
            messages.append(types.Content(role="user", parts=function_responses))
        else:
            print("Final response:")
            print(response.text)
            return
    sys.exit("number of allowed prompts has been exceeded")

if __name__ == "__main__":
    main()
