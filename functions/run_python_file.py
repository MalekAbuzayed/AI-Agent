import os
import subprocess
from google import genai
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="run python file in a specified path relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to run, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="Arguments to provide to the file that will be run"
            ),
        },
        required=["file_path"],
    ),
)
def run_python_file(working_directory, file_path, args=None):

    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))

        is_valid_path = os.path.commonpath([abs_working_dir, abs_file_path]) == abs_working_dir
        is_file = os.path.isfile(abs_file_path)

        if not is_valid_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not is_file:
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not abs_file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", abs_file_path]
        if args is not None:
            command.extend(args)

        output = subprocess.run(args = command, text=True, timeout=30, capture_output=True, cwd=abs_working_dir)
        text = ""
        if output.returncode != 0 :
             text+= f"Process exited with code {output.returncode} \n"

        if output.stdout is None and output.stdout is None:
             text+= "No output Produced\n"
        else:
            if output.stdout:
                text+= f"STDOUT: {output.stdout}"
            else:
                text+= f"STDERR: {output.stderr}"

        return text

    except Exception as e:
        return f"Error: executing python file: {e}"
