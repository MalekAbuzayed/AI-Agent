# AI Agent

A lightweight **AI coding agent built with Python and Google's Gemini API**.

This project was developed as part of the **Backend Development roadmap at Boot.dev** to explore how modern AI agents work internally, particularly **LLM tool calling, function execution, iterative agent loops, file-system interaction, and Python application architecture**.

Unlike a traditional chatbot that only generates text, this agent can decide when it needs to use tools to inspect files, read source code, execute Python programs, or modify files.

## Overview

The agent receives a natural-language task and sends it to Google's **Gemini 2.5 Flash** model.

The model has access to a set of predefined tools:

* List files in a directory
* Read file contents
* Execute Python files
* Write files

When the model requests a tool call, the application executes the corresponding Python function and sends the result back to Gemini.

This creates an iterative workflow:

```text
User Request
     │
     ▼
Gemini 2.5 Flash
     │
     ├──► Direct response
     │
     └──► Tool call
             │
             ▼
       Python Function
             │
             ▼
        Tool Result
             │
             ▼
       Gemini 2.5 Flash
             │
             ▼
       Final Response
```

The agent can perform multiple tool calls during a single request, with a maximum of 20 iterations.

## Features

* Google Gemini API integration
* Gemini 2.5 Flash model
* Function/tool calling
* Iterative agent execution loop
* File-system inspection
* File content reading
* Python file execution
* File writing
* Restricted working directory
* Path traversal protection
* Configurable system prompt
* Environment-variable based API key
* Optional verbose execution mode
* Token usage reporting
* Automated tests for individual tools

## Tech Stack

| Technology        | Purpose                                      |
| ----------------- | -------------------------------------------- |
| Python            | Core application and agent logic             |
| Google Gemini API | LLM reasoning and tool selection             |
| `google-genai`    | Gemini API client                            |
| `python-dotenv`   | Environment variable management              |
| uv                | Python environment and dependency management |
| pytest            | Testing                                      |
| Git / GitHub      | Version control                              |

The project uses the Google GenAI Python SDK and calls the `gemini-2.5-flash` model.

## Project Structure

```text
AI-Agent/
│
├── calculator/
│   └── ...
│
├── configs/
│   ├── config.py
│   └── system_prompt.py
│
├── functions/
│   ├── get_files_info.py
│   ├── get_file_content.py
│   ├── run_python_file.py
│   └── write_file.py
│
├── main.py
├── call_function.py
│
├── test_get_file_content.py
├── test_get_files_info.py
├── test_run_python_file.py
├── test_write_file.py
│
├── .python-version
├── pyproject.toml
└── uv.lock
```

The repository currently contains separate modules for the agent entry point, function dispatching, configuration, tool implementations, and tests.

## Getting Started

### Prerequisites

Make sure you have:

* Python 3.12 or the version specified by `.python-version`
* A Google Gemini API key
* `uv` installed

### Clone the repository

```bash
git clone https://github.com/MalekAbuzayed/AI-Agent.git
cd AI-Agent
```

### Install dependencies

Using `uv`:

```bash
uv sync
```

This creates/updates the project's Python environment according to the dependency configuration and lock file.

### Configure the API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

The application loads the environment variables using `python-dotenv` and raises an error if `GEMINI_API_KEY` is not available.

### Run the agent

The application accepts the user's request as a command-line argument.

```bash
uv run python main.py "your request here"
```

For example:

```bash
uv run python main.py "List the files in the current directory"
```

Or:

```bash
uv run python main.py "Read the contents of main.py"
```

### Verbose mode

Use `--verbose` to display additional execution information:

```bash
uv run python main.py "Inspect the project files" --verbose
```

Verbose mode reports information such as the original prompt, token usage, and function calls/results.

## How the Agent Works

### 1. User provides a task

The user provides a natural-language instruction through the command line.

```text
Inspect the calculator project and explain how it works.
```

The prompt is converted into a Gemini content message.

### 2. Gemini receives the available tools

The agent provides Gemini with a collection of function declarations describing the tools it can use.

The available functions are:

```text
get_files_info
get_file_content
run_python_file
write_file
```

These functions are registered through the Google GenAI SDK's function-declaration mechanism.

### 3. Gemini decides whether to use a tool

Gemini can either:

* Return a normal response, or
* Request one or more function calls

For example:

```text
User:
"Tell me what files are inside the calculator directory."

Gemini:
→ get_files_info(directory=".")
```

The application then executes the requested Python function.

### 4. Tool execution

`call_function.py` acts as the dispatcher between Gemini and the Python functions.

It maintains a mapping between the function names exposed to Gemini and their actual Python implementations:

```text
Gemini function name
        │
        ▼
call_function()
        │
        ├── get_files_info()
        ├── get_file_content()
        ├── run_python_file()
        └── write_file()
```

The dispatcher also supplies the working directory as `./calculator`, keeping tool operations scoped to the intended project area.

### 5. Tool result is returned to Gemini

After a function executes, its result is wrapped in a Gemini function-response object and added back to the conversation.

Gemini can then use that information to determine its next action.

### 6. Agent loop continues

The process repeats until Gemini produces a final response.

The current implementation allows up to **20 iterations** for a single request.

## Available Tools

### `get_files_info`

Lists the files contained within a specified directory.

The result includes:

* File name
* File size
* Whether the entry is a directory

The function also validates that the requested directory remains inside the permitted working directory.

Example:

```text
get_files_info(directory="pkg")
```

Possible result:

```text
- main.py: file_size=1234 bytes, is_dir=False
- calculator.py: file_size=842 bytes, is_dir=False
```

### `get_file_content`

Reads the contents of a specified file.

The function uses a configurable maximum character limit to prevent excessively large files from being passed into the model. If the file exceeds that limit, the result is explicitly marked as truncated.

Example:

```text
get_file_content(file="main.py")
```

### `run_python_file`

Allows the agent to execute a Python file inside the permitted working directory.

This enables the agent to perform a basic form of execution-based interaction rather than only reading source code.

For example, the agent can:

```text
1. Inspect a Python project
2. Read its source code
3. Execute a Python file
4. Inspect the result
5. Decide what to do next
```

### `write_file`

Provides the agent with the ability to create or modify files within the permitted working directory.

This allows the agent to move beyond analysis and perform controlled modifications to the project.

## Security Considerations

Because the agent can interact with the file system and execute Python code, restricting its working area is an important part of the implementation.

The tool functions perform path validation to prevent requested paths from escaping the permitted working directory.

For example, `get_files_info` resolves the requested path and checks that it remains within the configured working directory before accessing it.

Similarly, `get_file_content` verifies the requested file path before attempting to read it.

The current dispatcher explicitly assigns:

```text
./calculator
```

as the working directory for tool calls.

> **Important:** This project is intended as a learning project. An AI agent that can execute code and modify files should not be treated as a production-grade sandbox without additional security controls.

## System Prompt

The agent's behavior is configured through:

```text
configs/system_prompt.py
```

Separating the system prompt from the main application keeps the agent's behavioral instructions independent from the API and execution logic.

This makes it easier to experiment with:

* Agent behavior
* Tool usage instructions
* Task boundaries
* Response requirements

without modifying the core agent loop.

## Agent Architecture

The project separates the major responsibilities into several layers:

```text
                    ┌──────────────────┐
                    │    User Input    │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │     main.py      │
                    │ Agent Controller │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  Gemini 2.5      │
                    │     Flash        │
                    └────────┬─────────┘
                             │
                  ┌──────────┴──────────┐
                  │                     │
             Final Answer           Tool Call
                                        │
                                        ▼
                              ┌──────────────────┐
                              │ call_function.py │
                              │    Dispatcher    │
                              └────────┬─────────┘
                                       │
                    ┌──────────────────┼──────────────────┐
                    │                  │                  │
                    ▼                  ▼                  ▼
              Files Info         File Content       Run Python
                    │                  │                  │
                    └──────────────────┼──────────────────┘
                                       │
                                       ▼
                                  Write File
                                       │
                                       ▼
                                Tool Response
                                       │
                                       └──────► Gemini
```

This separation makes the project easier to understand and provides a clear foundation for adding additional tools.

## Function Calling Flow

The core agent interaction can be summarized as:

```text
1. Receive user prompt
        ↓
2. Send prompt + tool definitions to Gemini
        ↓
3. Gemini analyzes the request
        ↓
4. Gemini requests a tool call
        ↓
5. Dispatcher identifies the requested function
        ↓
6. Python function executes
        ↓
7. Function result is returned to Gemini
        ↓
8. Gemini analyzes the result
        ↓
9. Repeat if another tool is required
        ↓
10. Return final response
```

This is the key concept demonstrated by the project: **the LLM does not directly execute Python functions; it requests structured tool calls, and the application decides how those calls are actually executed.**

## Token Usage

The application retrieves token usage information from Gemini's response metadata.

When verbose mode is enabled, it reports:

```text
Prompt tokens
Response tokens
```

This provides visibility into the cost and size of individual model interactions.

## Testing

The repository includes tests for the individual tools:

```text
test_get_file_content.py
test_get_files_info.py
test_run_python_file.py
test_write_file.py
```

These tests help verify the behavior of the agent's tool layer independently from the Gemini API.

Run the test suite with:

```bash
uv run pytest
```

## Design Goals

The project focuses on understanding the fundamental building blocks behind an AI agent rather than building a large framework.

The main goals are:

* Understand LLM API integration
* Understand function calling
* Build a tool-dispatch system
* Connect an LLM to Python functions
* Maintain multi-step agent state
* Work with structured API responses
* Implement controlled file-system access
* Execute tools based on model decisions
* Test individual agent capabilities

## What I Learned

Building this project helped reinforce several concepts at the intersection of backend development and AI engineering:

* Python application architecture
* API integration
* Environment configuration
* LLM interaction
* Gemini function calling
* Tool schemas
* Agent loops
* Function dispatching
* Structured model responses
* File-system APIs
* Path validation
* Exception handling
* Command-line applications
* Automated testing
* Token usage tracking

## Limitations

This is a learning-focused implementation rather than a production AI coding agent.

Current limitations include:

* Single configured working directory
* Command-line interface only
* Limited tool set
* No persistent memory between executions
* No authentication layer
* No web browsing
* No database
* No sandboxed operating-system environment
* No streaming response interface
* No production-grade execution isolation

These limitations also provide natural directions for future development.

## Future Improvements

Possible extensions include:

* Add more development tools
* Add Git operations
* Add structured conversation history
* Add streaming responses
* Add a proper interactive CLI
* Add better error recovery
* Add tool execution timeouts
* Improve test coverage
* Add configurable working directories
* Add stronger execution sandboxing
* Add persistent agent memory
* Add support for multiple LLM providers
* Add structured tool execution logs
* Add a web interface or API layer

## Project Context

This project was built as part of the **Backend Development roadmap at Boot.dev** as a practical exercise in Python backend development and AI-agent fundamentals.

The goal was not simply to call an LLM API, but to understand how an LLM can be connected to application-defined tools and used as part of an iterative software system.
