# Auto-Terminal

Transform your terminal experience with natural language command translation. Forget complex commands - just ask in plain English!

## What It Does

Auto-Terminal uses AI to translate natural language into shell commands and execute them safely.

**Examples:**
- `auto show me the last 10 commits` → `git log --oneline -10`
- `auto list all python files` → `find . -name "*.py"`
- `auto what is my current directory` → `pwd`
- `auto search for TODO in javascript files` → `grep -r "TODO" --include="*.js"`

## Features

- **Natural Language Translation** - Speak to your terminal like a human
- **Smart Safety System** - Auto-executes safe commands, confirms dangerous ones
- **Free & Local** - Uses Ollama for free local LLM inference (no API costs!)
- **Shell Integration** - Works seamlessly in your existing workflow
- **Multiple Usage Modes** - Explicit commands or automatic command-not-found handling

## Quick Start

### Prerequisites

- Python 3.9 or higher
- macOS, Linux, or WSL
- Bash or Zsh shell

### Installation

1. **Clone or download this repository**

2. **Run the installation script:**
   ```bash
   ./install.sh
   ```

3. **Restart your terminal or reload your shell:**
   ```bash
   source ~/.zshrc  # or ~/.bashrc for bash
   ```

4. **Install and start Ollama** (if not already installed):
   ```bash
   # macOS
   brew install ollama

   # Start Ollama service
   ollama serve

   # In another terminal, pull a model
   ollama pull llama3.2
   ```

### Verify Installation

```bash
# Check if auto-terminal is installed
auto-terminal --version

# Check Ollama connection
auto-terminal check
```

## Usage

### Method 1: Explicit Commands (Recommended)

Use the `auto` command prefix:

```bash
auto show me the last 10 commits
auto list all files in this directory
auto find python files modified today
auto what is my git status
```

### Method 2: Direct CLI

Use the CLI directly for more control:

```bash
# Translate and execute
auto-terminal translate show me the last 10 commits

# Dry run (see command without executing)
auto-terminal translate --dry-run list all python files

# Use a different model
auto-terminal translate --model llama3.1 what files are here

# Check safety of a command
auto-terminal safety-check rm -rf /
```

### Method 3: Command-Not-Found Handler (Zsh only)

If you type a question that's not a recognized command, it will automatically translate:

```bash
# This will auto-translate because "what" is not a command
what are the last 10 commits

# Normal commands still work as usual
ls -la
git status
```

## Safety System

Auto-Terminal classifies commands into three categories:

### ✅ Safe (Auto-Execute)
Read-only commands that can't harm your system:
- `ls`, `cat`, `grep`, `find`, `git log`, `git status`, etc.

### ⚡ Moderate (Confirm)
Commands that modify state but are generally safe:
- `mkdir`, `touch`, `git add`, `git commit`, `npm install`, etc.

### ⚠️ Dangerous (Always Confirm)
Potentially destructive operations:
- `rm -rf`, `sudo`, `dd`, `chmod 777`, `reboot`, etc.

You'll always be prompted before executing moderate or dangerous commands.

## Configuration

Configuration is stored in `~/.auto-terminal/config.yaml`

Default configuration:
```yaml
llm:
  provider: ollama
  model: llama3.2
  base_url: http://localhost:11434

safety:
  auto_execute_safe: true
  confirm_moderate: true
  confirm_dangerous: true

ui:
  show_safety_info: true
  colored_output: true
```

Edit this file to customize behavior.

## CLI Commands

```bash
# Translate and execute natural language
auto-terminal translate <query>

# Dry run (show command without executing)
auto-terminal translate --dry-run <query>

# Use a different model
auto-terminal translate --model llama3.1 <query>

# Check Ollama status and available models
auto-terminal check

# Check safety level of a command
auto-terminal safety-check <command>

# Show version
auto-terminal --version

# Show help
auto-terminal --help
```

## Ollama Models

Recommended models for different needs:

- **llama3.2** (default) - Good balance of speed and accuracy (3B params)
- **llama3.2:1b** - Fastest, good for simple commands (1B params)
- **llama3.1** - More accurate for complex translations (8B params)
- **mistral** - Alternative model, good performance

Install models:
```bash
ollama pull llama3.2
ollama pull llama3.2:1b
ollama pull llama3.1
```

## Examples

```bash
# Git operations
auto show me recent commits
auto what branch am I on
auto show me what files changed in the last commit

# File operations
auto list all javascript files
auto find files larger than 100MB
auto count lines in python files

# System info
auto what is my current directory
auto show disk usage
auto what processes are running

# Search
auto search for TODO in all files
auto find files containing "function"
auto grep for error in log files
```

## Troubleshooting

### "Cannot connect to Ollama"

Make sure Ollama is running:
```bash
ollama serve
```

### "No models found"

Pull a model:
```bash
ollama pull llama3.2
```

### Command not in PATH

Add Python scripts to your PATH:
```bash
export PATH="$HOME/.local/bin:$PATH"
```

Add this to your `.zshrc` or `.bashrc` to make it permanent.

### Shell integration not working

1. Make sure you restarted your terminal or ran `source ~/.zshrc`
2. Check that the integration is in your shell config:
   ```bash
   grep auto_terminal ~/.zshrc
   ```

## Uninstalling

Run the uninstall script:
```bash
./uninstall.sh
```

Or manually:
1. Remove the `source` line from `~/.zshrc` or `~/.bashrc`
2. Run `pip3 uninstall auto-terminal`
3. Delete `~/.auto-terminal` directory (optional)

## Development

### Project Structure

```
auto-terminal/
├── auto_terminal/          # Python package
│   ├── cli.py             # CLI entry point
│   ├── classifier.py      # Natural language detection
│   ├── llm.py             # LLM translation
│   ├── safety.py          # Safety classification
│   ├── executor.py        # Command execution
│   └── config.py          # Configuration management
├── shell_integration/     # Shell scripts
│   ├── auto_terminal.sh   # Bash integration
│   └── auto_terminal.zsh  # Zsh integration
├── install.sh            # Installation script
├── uninstall.sh          # Uninstall script
└── README.md            # This file
```

### Installing in Development Mode

```bash
pip3 install -e .
```

## How It Works

1. **Input Classification** - Detects if input is natural language or already a command
2. **LLM Translation** - Sends natural language to Ollama for translation
3. **Safety Analysis** - Classifies the command as safe, moderate, or dangerous
4. **Execution** - Auto-executes safe commands or prompts for confirmation
5. **Output** - Shows command output in real-time

## Privacy & Security

- **100% Local** - All processing happens on your machine
- **No Data Sent** - Nothing is sent to external servers (when using Ollama)
- **Open Source** - Full transparency of what runs
- **Safety First** - Confirms dangerous operations before execution

## License

MIT License - Feel free to use, modify, and distribute!

## Contributing

Contributions are welcome! Areas for improvement:

- Additional LLM provider support (OpenAI, Anthropic)
- Better natural language patterns
- Enhanced safety classification
- Fish shell support
- Windows PowerShell support
- Command history/learning

## Credits

Inspired by natural language terminal tools and the power of local LLMs via Ollama.

---

**Made with** ❤️ **for developers who forget terminal commands**
