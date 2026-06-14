# AI Coding Agent (Tool-Using LLM)

## Overview

This project is a simple AI Coding Agent built using an LLM (e.g., GPT-4.1) that can interact with a local codebase using tools.
The agent can read files, edit files, list directories, and execute shell commands in a controlled loop until a task is completed.

The goal is to simulate how modern AI coding assistants work under the hood (like Cursor or Codex-style agents).

---

## Features

* Natural language understanding of user requests
* File system exploration
* File reading and modification
* Command execution in a controlled environment
* Multi-step reasoning loop (Agent loop)
* User approval system for safety
* Tool-based interaction with the environment

---

## Architecture

The system is built around an **Agent Loop**:

1. User input is added to the message state
2. Messages are sent to the LLM with available tools
3. The LLM may:

   * Return a final answer, OR
   * Request tool execution (`tool_calls`)
4. Tools are executed in Python
5. Results are sent back to the LLM
6. Loop continues until the goal is achieved

---

## Tools Available

### 1. edit_file

Replaces text inside a file or creates a new file.

### 2. run_command

Executes shell commands inside a working directory.

### 3. list_directory

Lists files and folders in a given directory.

### 4. read_file_content

Reads and returns file content (with truncation for large files).

---

## Safety Features

* User approval required before running shell commands
* User approval required before editing files
* Error handling for filesystem and encoding issues
* Step limit to prevent infinite loops

---

## How It Works

Example flow:

```
User → Agent → LLM → Tool Call → Python Tool Execution → Result → LLM → Final Answer
```

---

## Tech Stack

* Python
* OpenAI API (Chat Completions with tools)
* JSON tool calling interface
* Subprocess module for command execution
* File system operations (os, open)

---

## Running the Project

1. Install dependencies:

```bash
pip install openai
```

2. Set API key:

```bash
export OPENAI_API_KEY=your_key
```

3. Run the agent:

```bash
python main.py
```

---

## Purpose

This project is for educational purposes to understand:

* How LLM agents work internally
* Tool calling mechanisms
* Agent loops and state management
* Basic building blocks of AI coding assistants

---

## Future Improvements

* Add memory system (long-term memory)
* Add RAG for project context
* Add better diff-based file editing
* Add sandboxed execution environment
* Add streaming responses

---
