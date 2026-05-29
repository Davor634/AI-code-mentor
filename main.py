import sys
import os
import subprocess
import re

from config import load_environment, HISTORY_FILE, MTIMES_FILE, MAX_HISTORY_TURNS
from file_system import (
    load_json,
    save_json,
    get_changed_files,
    read_file,
    get_file_imports,
    write_updated_file,
    find_project_root,
)
from ai_agent import init_ai, create_chat_session, extract_history


def main():
    if len(sys.argv) < 2:
        print(
            "Usage: python main.py [guide|hint|review|check_arch|update_state|reset] [file_path]"
        )
        return

    command = sys.argv[1]
    current_file_path = sys.argv[2] if len(sys.argv) > 2 else ""

    abs_file_path = ""
    if current_file_path:
        abs_file_path = os.path.abspath(current_file_path)

    start_path = abs_file_path if abs_file_path else os.getcwd()
    project_root = find_project_root(start_path)

    os.chdir(project_root)

    if abs_file_path:
        current_file_path = os.path.relpath(abs_file_path, project_root)

    print(f"📁 Project Root: {project_root}")
    if current_file_path:
        print(f"📄 Active File: {current_file_path}")

    if command == "reset":
        if os.path.exists(HISTORY_FILE):
            os.remove(HISTORY_FILE)
        if os.path.exists(MTIMES_FILE):
            os.remove(MTIMES_FILE)
        print("🧹 Mentor memory wiped. Next command will load the full codebase.")
        return

    api_key = load_environment()
    init_ai(api_key)

    history = load_json(HISTORY_FILE, [])
    saved_mtimes = load_json(MTIMES_FILE, {})

    mentor_dir = os.path.dirname(os.path.abspath(__file__))
    rules_path = os.path.join(mentor_dir, "DOCS", "MENTOR_RULES.md")
    rules = read_file(rules_path)

    if len(history) >= MAX_HISTORY_TURNS:
        print("🧹 Conversation getting too long. Automatically resetting AI context...")
        history = []
        saved_mtimes = {}

    changed_files, new_mtimes = get_changed_files(saved_mtimes)
    is_first_run = len(saved_mtimes) == 0

    context_update = ""
    if is_first_run:
        print("📦 Initializing Mentor with FULL codebase...")
        context_update = "SYSTEM NOTIFICATION: We are starting a new session. Here is the ENTIRE codebase currently:\n"
        for f in changed_files:
            context_update += f'\n<file path="{f}">\n{read_file(f)}\n</file>\n'
    elif changed_files:
        print(f"⚡ Sending {len(changed_files)} updated files to Mentor...")
        context_update = "SYSTEM NOTIFICATION: Update your mental model. The following files have been modified or created since our last chat:\n"
        for f in changed_files:
            context_update += f'\n<file path="{f}">\n{read_file(f)}\n</file>\n'

    if command == "guide":
        user_request = """Look at TODO.md. I need to know my exact next step. 
            Format your response exactly like this:

                # 🎯 IMMEDIATE NEXT STEP
                **Action:** [Brief explanation of the goal]
                **Exact Checklist:**
                - [Item 1]
                - [Item 2]

                CRITICAL RULE: NEVER use 'e.g.', 'etc.', or give partial examples. If I need to create directories, print the EXACT, complete `mkdir` command or list EVERY single directory name. If I need to add modules to build.zig, list EVERY single module name. Be concrete, exhaustive, and highly specific."""
    elif command == "hint":
        user_request = f"I am looking at `{current_file_path}`. Format your response starting with:\n\n# 💡 HINT FOR {os.path.basename(current_file_path)}\n\nGive me ONE small nudge. Do NOT write the code for me."
    elif command == "review":
        compiler_status = ""
        print("⚙️ Running 'zig build' in background...")
        try:
            result = subprocess.run(["zig", "build"], capture_output=True, text=True)
            if result.returncode != 0:
                compiler_status = f"\n\n🚨 THE COMPILER IS CURRENTLY FAILING WITH THIS ERROR:\n{result.stderr}\n\nHelp the user understand and fix this specific error."
            else:
                compiler_status = "\n\n✅ The project currently compiles successfully. Focus on architecture, memory management, or best practices."
        except Exception:
            pass

        user_request = f"Review `{current_file_path}`. Point out errors, memory issues, or architecture violations. Do not write the code for me, just mentor me.{compiler_status}"
    elif command == "check_arch":
        user_request = "Check all imports across all files you know about. Tell me if I have violated any dependency rules (e.g., renderer depending on ecs)."
    elif command == "update_state":
        user_request = f"""
        Review the progress on `{current_file_path}`. If the task from TODO.md is complete, output ONLY the fully rewritten Markdown for docs/STATE.md and docs/TODO.md using these exact tags:
        <update file="docs/TODO.md">[new content]</update>
        <update file="docs/STATE.md">[new content]</update>
        If not done, explain what is missing.
        """
    else:
        user_request = command

    active_dependencies = get_file_imports(current_file_path)
    if active_dependencies:
        user_request += f"\n\nCRITICAL CONTEXT: The file you are reviewing imports these files. Here is their EXACT current code so you don't have to guess:\n{active_dependencies}"

    final_prompt = f"{context_update}\n\nUSER REQUEST:\n{user_request}"

    chat = create_chat_session(rules, history)

    print("🧠 Mentor is thinking...\n" + "-" * 40)
    response = chat.send_message(final_prompt)

    if command == "update_state" and "<update file=" in response.text:
        pattern = r'<update file="(.*?)">\n?(.*?)\n?</update>'
        matches = re.findall(pattern, response.text, re.DOTALL)
        for file_path, new_content in matches:
            write_updated_file(file_path, new_content)
            new_mtimes[file_path] = os.path.getmtime(file_path)
        print("\nMentor says: State updated successfully. Check your Obsidian vault.")
    else:
        print(response.text)

    save_json(HISTORY_FILE, extract_history(chat))
    save_json(MTIMES_FILE, new_mtimes)


if __name__ == "__main__":
    main()
