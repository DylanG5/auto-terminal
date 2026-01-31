#!/bin/bash
# Installation script for auto-terminal

set -e

echo "🚀 Installing Auto-Terminal..."
echo ""

# Detect shell
SHELL_NAME=$(basename "$SHELL")
SHELL_RC=""

if [[ "$SHELL_NAME" == "zsh" ]]; then
    SHELL_RC="$HOME/.zshrc"
    INTEGRATION_FILE="$(pwd)/shell_integration/auto_terminal.zsh"
elif [[ "$SHELL_NAME" == "bash" ]]; then
    SHELL_RC="$HOME/.bashrc"
    INTEGRATION_FILE="$(pwd)/shell_integration/auto_terminal.sh"
else
    echo "⚠️  Unsupported shell: $SHELL_NAME"
    echo "Supported shells: bash, zsh"
    exit 1
fi

echo "Detected shell: $SHELL_NAME"
echo "Shell config: $SHELL_RC"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not found."
    echo "Please install Python 3.9 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✅ Python $PYTHON_VERSION found"

# Install Python package
echo ""
echo "📦 Installing Python package..."
pip3 install -e . || {
    echo "⚠️  pip install failed. Trying with --user flag..."
    pip3 install --user -e .
}

# Verify installation
if command -v auto-terminal &> /dev/null; then
    echo "✅ auto-terminal CLI installed"
else
    echo "⚠️  auto-terminal command not found in PATH"
    echo "You may need to add Python scripts to your PATH"
    echo "Try: export PATH=\"\$HOME/.local/bin:\$PATH\""
fi

# Check if Ollama is installed
echo ""
echo "🔍 Checking for Ollama..."
if command -v ollama &> /dev/null; then
    echo "✅ Ollama found"

    # Check if Ollama is running
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "✅ Ollama is running"

        # List available models
        MODELS=$(ollama list 2>/dev/null | tail -n +2 | awk '{print $1}')
        if [[ -n "$MODELS" ]]; then
            echo "✅ Available models:"
            echo "$MODELS" | sed 's/^/   - /'
        else
            echo "⚠️  No models installed"
            echo ""
            echo "📥 Installing llama3.2 model (recommended)..."
            ollama pull llama3.2
        fi
    else
        echo "⚠️  Ollama is not running"
        echo "Start it with: ollama serve"
    fi
else
    echo "⚠️  Ollama not found"
    echo ""
    echo "Please install Ollama:"
    echo "  macOS: brew install ollama"
    echo "  Or visit: https://ollama.ai"
    echo ""
    echo "After installing, run:"
    echo "  ollama serve"
    echo "  ollama pull llama3.2"
fi

# Add shell integration
echo ""
echo "🔧 Setting up shell integration..."

INTEGRATION_LINE="source $INTEGRATION_FILE"

if grep -q "source.*auto_terminal" "$SHELL_RC" 2>/dev/null; then
    echo "✅ Shell integration already configured"
else
    echo "" >> "$SHELL_RC"
    echo "# Auto-Terminal integration" >> "$SHELL_RC"
    echo "$INTEGRATION_LINE" >> "$SHELL_RC"
    echo "✅ Added integration to $SHELL_RC"
fi

# Done
echo ""
echo "✨ Installation complete!"
echo ""
echo "Next steps:"
echo "  1. Restart your terminal or run: source $SHELL_RC"
if ! command -v ollama &> /dev/null; then
    echo "  2. Install Ollama: brew install ollama"
    echo "  3. Start Ollama: ollama serve"
    echo "  4. Pull a model: ollama pull llama3.2"
elif ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "  2. Start Ollama: ollama serve"
fi
echo ""
echo "Usage:"
echo "  auto show me the last 10 commits"
echo "  auto list all python files"
echo "  auto what is my current directory"
echo ""
echo "For help: auto-terminal --help"
