import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import available_functions
from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file
from functions.write_file import write_file
from prompts import system_prompt


def main():
    if len(sys.argv) < 2:
        print("No prompt provided!")
        sys.exit(1)

    verbose = False
    user_prompt = " ".join(sys.argv[1:])
    if "verbose" in user_prompt:
        verbose = True
        user_prompt = user_prompt.replace("--verbose", "")
        print(f"User prompt: {user_prompt}")

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]
    max_runs = 20
    run = 0
    while run < max_runs:
        try:
            response_text = generate_content(client, messages, verbose)
            if response_text:
                print(f"Final response:\n{response_text}")
                break

            run += 1
        except Exception as e:
            print(f"Error in run {run}: {e}")


def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )

    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    if not response.function_calls:
        return response.text

    function_responses = []
    for function_call_part in response.function_calls:
        content = call_function(function_call_part, verbose=verbose)
        if not content.parts or not content.parts[0].function_response:
            raise Exception(f"No response from calling {function_call_part.name}")
        else:
            if verbose:
                print(f"-> {content.parts[0].function_response.response}")
        function_responses.append(content.parts[0])
        function_message = types.Content(role="user", parts=content.parts)

    if not function_responses:
        raise Exception("No results from any functions!")

    messages.append(types.Content(role="user", parts=function_responses))


def call_function(function_call_part, verbose=False):
    result = ""
    working_directory = "./calculator"
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")

    function_map = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }
    if function_call_part.name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"},
                )
            ],
        )

    result = function_map[function_call_part.name](
        working_directory, **function_call_part.args
    )
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call_part.name,
                response={"result": result},
            )
        ],
    )


if __name__ == "__main__":
    main()
