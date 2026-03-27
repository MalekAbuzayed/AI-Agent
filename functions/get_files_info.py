import os
def get_files_info(working_directory, directory="."):
    try:
        abs_working_directory = os.path.abspath(f"{working_directory}")
        target_dir = os.path.normpath(os.path.join(abs_working_directory, directory))

        valid_target_dir = os.path.commonpath([abs_working_directory, target_dir]) == abs_working_directory
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        files = []
        for file in os.listdir(target_dir):
            file_path = os.path.join(target_dir, file)
            file_size = os.path.getsize(file_path)
            files.append(f"- {file}: file_size={file_size} bytes, is_dir={os.path.isdir(file_path)}")

        return "\n".join(files)
    except Exception as error:
        return f"Error: {error}"
