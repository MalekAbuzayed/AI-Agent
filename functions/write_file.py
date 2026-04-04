import os
from google import genai
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a file in a specified directory relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path to write content to, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write to the file"
            ),
        },
        required=["file_path", "content"], 
    ),
)
def write_file(working_directory, file_path, content):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))

        is_valid_path = os.path.commonpath([abs_working_dir, abs_file_path]) == abs_working_dir
        is_file = not os.path.isdir(abs_file_path)

        if not is_valid_path:
            return f'Error: Cannot write to "{abs_file_path}" as it is outside the permitted working directory'

        if not is_file:
            return f'Error: Cannot write to "{abs_file_path}" as it is a directory'
        os.makedirs(file_path, exist_ok=True)

        with open(abs_file_path, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{abs_file_path}" ({len(content)} characters written)'
    except Exception as error:
        return f"Error: {error}"
