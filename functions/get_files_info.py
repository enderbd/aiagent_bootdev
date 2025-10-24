import os

from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)


def get_files_info(working_directory, directory="."):
    wd_abs_path = os.path.abspath(working_directory)
    dir_abs_path = os.path.abspath(os.path.join(working_directory, directory))
    if not dir_abs_path.startswith(wd_abs_path):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(dir_abs_path):
        return f'Error: "{directory}" is not a directory'

    info_str = ""
    try:
        for name in os.listdir(dir_abs_path):
            file_size = os.path.getsize(os.path.join(dir_abs_path, name))
            is_dir = os.path.isdir(os.path.join(dir_abs_path, name))
            info_str += f"- {name}: file_size={file_size} bytes, is_dir={is_dir}\n"
    except Exception as e:
        return f"Error: {e}"

    info_str = info_str[:-1]
    return info_str
