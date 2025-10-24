import os

from google.genai import types

from .config import MAX_CHARACTERS

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=f"Reads and outputs max {MAX_CHARACTERS} content of a file in the specified directory, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path of the file we want to output the content, relative to the working directory.",
            ),
        },
        required=["file_path"],
    ),
)


def get_file_content(working_directory, file_path):
    wd_abs_path = os.path.abspath(working_directory)
    file_abs_path = os.path.abspath(os.path.join(working_directory, file_path))
    if not file_abs_path.startswith(wd_abs_path):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(file_abs_path):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    try:
        with open(file_abs_path, "r") as f:
            file_content = f.read(MAX_CHARACTERS)
            if os.path.getsize(file_abs_path) > MAX_CHARACTERS:
                file_content += (
                    f'[...File "{file_path}" truncated at {MAX_CHARACTERS} characters]'
                )
            return file_content
    except Exception as e:
        return f"Error: {e}"
