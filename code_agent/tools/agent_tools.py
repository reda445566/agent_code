import os
import subprocess

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "edit_file",
            "description": "Apply a diff to a file by replacing occurrences of find_str with replace_str.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "The name of the file to modify",
                    },
                    "find_str": {
                        "type": "string",
                        "description": "The string to find in the file",
                    },
                    "replace_str": {
                        "type": "string",
                        "description": "The string to replace with",
                    },
                },
                "required": ["filename", "find_str", "replace_str"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": "Run a shell command and return its output and error code.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "The command to run in the shell",
                    },
                    "working_dir": {
                        "type": "string",
                        "description": "The working directory to run the command in",
                    },
                },
                "required": ["command", "working_dir"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "List the contents of a directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "The path to the directory to list.",
                    },
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file_content",
            "description": "Read and return the content of a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "The path to the file to read.",
                    },
                },
                "required": ["path"],
            },
        },
    },
]


def edit_file(filename: str, find_str: str, replace_str: str) -> bool:
    if not os.path.exists(filename) and find_str == "":
        with open(filename, "w", encoding="utf-8") as file:
            file.write(replace_str)
        return True

    try:
        with open(filename, "r", encoding="utf-8") as file:
            content = file.read()

        if find_str in content:
            new_content = content.replace(find_str, replace_str)
            with open(filename, "w", encoding="utf-8") as file:
                file.write(new_content)
            return True
    except FileNotFoundError:
        print(f"File {filename} not found and find_str is not empty.")

    return False


def run_command(command: str, working_dir: str) -> tuple[str, int]:
    try:
        process = subprocess.Popen(
            command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            cwd=working_dir,
        )

        output, _ = process.communicate()
        error_code = process.returncode

        if len(output) > 2000:
            output = (
                output[:1000]
                + "\n\n[...content clipped...]\n\n"
                + output[-1000:]
            )

        return output, error_code
    except Exception as exc:
        return str(exc), 1


def list_directory(path: str = ".") -> str:
    try:
        items = os.listdir(path)

        if not items:
            return f"Directory '{path}' is empty."

        result = f"Contents of directory '{path}':\n"
        for item in items:
            full_path = os.path.join(path, item)
            item_type = "Directory" if os.path.isdir(full_path) else "File"
            result += f"- {item} ({item_type})\n"

        return result.strip()
    except FileNotFoundError:
        return f"Error: Directory '{path}' not found."
    except PermissionError:
        return f"Error: Permission denied to access '{path}'."
    except Exception as exc:
        return f"Error listing directory '{path}': {str(exc)}"


def read_file_content(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8") as file:
            content = file.read()
            if len(content) > 2000:
                content = (
                    content[:1000]
                    + "\n\n[...content clipped...]\n\n"
                    + content[-1000:]
                )
        return content
    except FileNotFoundError:
        return f"Error: File '{path}' not found."
    except PermissionError:
        return f"Error: Permission denied to access '{path}'."
    except UnicodeDecodeError:
        return (
            f"Error: Unable to decode '{path}'. "
            "The file might be binary or use an unsupported encoding."
        )
    except Exception as exc:
        return f"Error reading file '{path}': {str(exc)}"
