# AI Code Mentor

A modular, editor-agnostic AI-powered developer assistant and mentor designed to guide you through building software. It integrates with Google Gemini (`gemini-2.5-flash`) to analyze codebase changes incrementally, maintaining a continuous conversation history while protecting against context bloat.

By analyzing only changed files (delta updates) and managing conversations in project-specific states, it behaves like an interactive, lightweight pair-programmer.

## Features & Architecture

- **Context-Aware Delta Updates:** Scans only files modified or added since your last interaction, avoiding sending the entire codebase on every single prompt.
- **Global Rules, Local Projects:** Your core mentor rules (`MENTOR_RULES.md`) and API keys (`.env`) live globally in this repository, while individual project states (`TODO.md`, `STATE.md`, chat logs) live inside the projects you are building.
- **Robust Path Resolution:** Automatically traverses upward from any file or subdirectory to find the correct project root (containing `build.zig` or `.git`) and aligns itself perfectly.
- **Neovim Async Integration:** Run the mentor directly from Neovim using asynchronous jobs so your editor never freezes.

---

## Setup & Installation

### 1. Prerequisites
Ensure you have Python 3 installed. Clone this repository to a directory of your choice (e.g., `~/git/AI-code-mentor/`).

Install the required Google GenAI SDK:
```bash
pip install google-generativeai
```

### 2. Configure Environment Variables
Create a `.env` file in the root of the `AI-code-mentor` folder:
```env
GEMINI_API_KEY="your_actual_gemini_api_key_here"
```

### 3. Centralized Rules
Add your general developer instructions/mentor guidelines inside `DOCS/MENTOR_RULES.md`. The AI will reference these instructions to maintain its teaching tone.

### 4. Optional: Setup a Global Alias
For convenience, add a shell alias in your `~/.zshrc` or `~/.bashrc`:
```bash
alias mentor="python3 ~/git/AI-code-mentor/main.py"
```

---

## Available CLI Commands

The mentor supports various commands depending on your immediate development needs. You run them from your target project directory:

| Command | Usage | Description |
| :--- | :--- | :--- |
| **`guide`** | `mentor guide` | Looks at `docs/TODO.md` and generates your exact next engineering checklist. |
| **`hint`** | `mentor hint <file>` | Gives you a small architectural nudge or logical guide for the given file without writing the code for you. |
| **`review`** | `mentor review <file>` | Checks your code for logic, memory, or architectural issues. Automatically runs `zig build` in the background to catch and explain compilation errors. |
| **`check_arch`** | `mentor check_arch` | Reviews your codebase import statements to check for dependency rule violations. |
| **`update_state`** | `mentor update_state <file>` | Automatically rewrites `docs/STATE.md` and `docs/TODO.md` with XML update tags if you finished your task. |
| **`reset`** | `mentor reset` | Wipes the temporary chat history and modified-time tracking for the active project to start a fresh context. |

---

## Neovim Integration

To integrate the mentor into Neovim asynchronously, place the following Lua code in your configuration (e.g., `~/.config/nvim/lua/custom/ai_mentor.lua`):
```lua

-- Mappings
local map = vim.keymap.set
map("n", "<leader>mg", function() _G.run_mentor("guide", false) end, { desc = "Mentor: Project Guide" })
map("n", "<leader>mr", function() _G.run_mentor("review", true) end, { desc = "Mentor: Review Code" })
map("n", "<leader>mh", function() _G.run_mentor("hint", true) end, { desc = "Mentor: Give Hint" })
map("n", "<leader>ma", function() _G.run_mentor("check_arch", false) end, { desc = "Mentor: Architecture Check" })
map("n", "<leader>ms", function() _G.run_mentor("update_state", true) vim.cmd("checktime") end, { desc = "Mentor: Update State & TODO" })
map("n", "<leader>mc", function() _G.run_mentor("reset", false) end, { desc = "Mentor: Clear AI Context" })
```
```

---
