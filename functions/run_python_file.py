import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file within the working directory and returns the output from the interpreter",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The python file path, relative to the working directory. Has to be a python file.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING, description="List of string arguments"
                ),
                description="List of arguments for the python script",
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(working_directory, file_path, args=[]):
    wd_abs_path = os.path.abspath(working_directory)
    file_abs_path = os.path.abspath(os.path.join(working_directory, file_path))
    if not file_abs_path.startswith(wd_abs_path):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(file_abs_path):
        return f'Error: File "{file_path}" not found.'

    if not file_abs_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        command = ["uv", "run", file_abs_path] + args
        result = subprocess.run(
            command,
            timeout=30,
            capture_output=True,
            text=True,
            cwd=wd_abs_path,
        )
        output = ""
        if result.stdout:
            output = f"STDOUT:\n{result.stdout}\n"
        if result.stderr:
            output += f"STDERR:\n{result.stderr}\n"
        if result.returncode != 0:
            output += f"Process exited with code {result.returncode}"
        return output if output else "No output produced"
    except Exception as e:
        return f"Error: executing Python file: {e}"
