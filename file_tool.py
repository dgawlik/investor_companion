import os
from typing import Literal

import logging


def read_file_tool(filepath: str) -> str:
    """
    Reads the contents of a text file from the local file system.

    Args:
        filepath: The exact path (string) to the file on the local disk (e.g., 'notes/draft.txt').
                  The LLM must provide a complete and specific file path.
    Returns:
        The content of the file as a string, or an error message if the file is not found.
    """
    try:
        # Security Note: This is running in your local environment and has access to
        # files. In a production environment, you would strictly control access.
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        logging.info(f"Read file '{filepath}' successfully.")
        return f"Successfully read file '{filepath}'. Content:\n---\n{content}\n---"
    except FileNotFoundError:
        logging.error(f"File not found at path: {filepath}. Please ensure the path is correct.")
        return f"ERROR: File not found at path: {filepath}. Please ensure the path is correct."
    except Exception as e:
        logging.error(f"Error reading file: {e}")
        return f"ERROR reading file: {e}"

def write_file_tool(filepath: str, content: str, mode: Literal["overwrite", "append"] = "overwrite") -> str:
    """
    Writes content to a text file on the local file system.

    Args:
        filepath: The exact path (string) to the file on the local disk (e.g., 'output/report.md').
        content: The text content to write to the file.
        mode: The write mode. Must be either 'overwrite' (deletes existing content) or
              'append' (default, adds content to the end of the file).
    Returns:
        A status message indicating success or failure.
    """

    logging.info(f"Writing to file '{filepath}' with mode '{mode}' content: {content}.")

    try:
        if mode == "overwrite":
            write_mode = 'w'
        elif mode == "append":
            write_mode = 'a'
        else:
            return "ERROR: Invalid mode specified. Use 'overwrite' or 'append'."

        # Ensure the directory exists before writing the file
        os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)

        with open(filepath, write_mode, encoding='utf-8') as f:
            f.write(content)

        return f"Successfully wrote content to file '{filepath}' using mode '{mode}'."

    except Exception as e:
        return f"ERROR writing file: {e}"