import os
from configs.config import MAX_CHARS
from google import genai
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Lists the content of a specified file relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file": types.Schema(
                type=types.Type.STRING,
                description="File path to list content from, relative to the working directory ",
            ),
        },
        required = ["file"],
    ),
)
def get_file_content(working_directory, file):
    try:
        abs_working_path = os.path.abspath(working_directory)
        file_path = os.path.normpath(os.path.join(abs_working_path, file))

        is_valid_path = os.path.commonpath([abs_working_path, file_path])

        if not is_valid_path:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(file_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(file_path, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            if f.read(1):
                file_content_string += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return file_content_string
    except Exception as error:
        return f"Error: {error}"
