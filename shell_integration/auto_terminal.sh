#!/bin/bash
# Auto-Terminal shell integration for bash/zsh
#
# This script intercepts commands and translates natural language to shell commands.
# Add to your .bashrc or .zshrc:
#   source /path/to/auto_terminal.sh

# Check if auto-terminal CLI is available
if ! command -v auto-terminal &> /dev/null; then
    echo "Warning: auto-terminal command not found. Please install it first."
    return 1
fi

# Store the original preexec hook if it exists (for zsh)
if [[ -n "$ZSH_VERSION" ]]; then
    # For zsh, we use the preexec hook
    autoload -Uz add-zsh-hook

    _auto_terminal_preexec() {
        # This is called just before a command is executed
        # We don't intercept here in the hook-based approach
        return 0
    }

    # Note: The hook approach is complex. Instead, we'll use a function wrapper.
fi

# Function to check if input is likely a command or natural language
_is_natural_language() {
    local input="$1"

    # Simple heuristics
    if [[ "$input" =~ ^(what|how|show|list|find|get|display|tell)[[:space:]] ]]; then
        return 0  # Is natural language
    fi

    if [[ "$input" =~ \?$ ]]; then
        return 0  # Ends with ?, likely a question
    fi

    # Check if it starts with a known command
    local first_word="${input%% *}"
    if command -v "$first_word" &> /dev/null; then
        return 1  # Is a command
    fi

    # Default: not natural language
    return 1
}

# Main wrapper function
# Users can use 'auto' prefix for natural language commands
auto() {
    if [ -z "$*" ]; then
        echo "Usage: auto <natural language query>"
        echo "Example: auto show me the last 10 commits"
        return 1
    fi

    auto-terminal translate "$@"
}

# Alternative: 'ask' command for clarity
ask() {
    auto "$@"
}

# Export functions
export -f auto
export -f ask

# Print helper message on first load
if [[ -z "$AUTO_TERMINAL_LOADED" ]]; then
    export AUTO_TERMINAL_LOADED=1
    echo "✨ Auto-Terminal loaded!"
    echo "   Use: auto <natural language>"
    echo "   Example: auto show me the last 10 commits"
fi
