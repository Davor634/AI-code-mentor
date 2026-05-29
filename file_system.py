import os
import re
import json
from config import IGNORE_DIRS, IGNORE_EXTS


def find_project_root(start_path):
    """
    Traverse upwards from start_path to find a directory containing build.zig or .git.
    Returns the absolute path of the root directory, or start_path if none is found.
    """
    current = os.path.abspath(start_path)
    if os.path.isfile(current):
        current = os.path.dirname(current)

    while True:
        if os.path.exists(os.path.join(current, "build.zig")) or os.path.exists(
            os.path.join(current, ".git")
        ):
            return current

        parent = os.path.dirname(current)
        if parent == current:  # Reached file system root (e.g., / or C:\)
            break
        current = parent

    return os.path.abspath(start_path)


def read_file(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


def load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                return json.load(f)
        except Exception:
            return default
    return default


def save_json(path, data):
    dir_name = os.path.dirname(path)

    # Safely create the directory path if it doesn't exist yet
    if dir_name and not os.path.exists(dir_name):
        os.makedirs(dir_name, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_changed_files(saved_mtimes):
    """Returns a list of files that changed since last run, and the new mtimes."""
    changed_files = []
    current_mtimes = {}

    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for f in files:
            if any(f.endswith(ext) for ext in IGNORE_EXTS):
                continue

            file_path = os.path.join(root, f)
            # Only track specific extensions to save time
            if f.endswith(".zig") or f.endswith(".md") or f == "build.zig":
                mtime = os.path.getmtime(file_path)
                current_mtimes[file_path] = mtime

                # If file is new or modified since last check
                if file_path not in saved_mtimes or saved_mtimes[file_path] < mtime:
                    changed_files.append(file_path)

    return changed_files, current_mtimes


def write_updated_file(file_path, new_content):
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(new_content.strip())
    print(f"✅ Auto-updated {file_path}")


def get_file_imports(file_path):
    if not file_path or not os.path.exists(file_path):
        return ""

    content = read_file(file_path)
    imports = re.findall(r'@import\("([^"]+\.zig)"\)', content)

    dependency_context = ""
    current_dir = os.path.dirname(file_path)

    for imp in imports:
        dep_path = os.path.normpath(os.path.join(current_dir, imp))
        if os.path.exists(dep_path):
            dependency_context += f'\n<dependency file="{dep_path}">\n{read_file(dep_path)}\n</dependency>\n'

    return dependency_context
