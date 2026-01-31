#!/bin/zsh
# Auto-Terminal shell integration for zsh
#
# This provides intelligent command interception for natural language.
# Add to your .zshrc:
#   source /path/to/auto_terminal.zsh

# Check if auto-terminal CLI is available
if ! command -v auto-terminal &> /dev/null; then
    print "Warning: auto-terminal command not found. Please install it first."
    return 1
fi

# Main wrapper function for explicit natural language commands
auto() {
    if [[ -z "$*" ]]; then
        print "Usage: auto <natural language query>"
        print "Example: auto show me the last 10 commits"
        return 1
    fi

    auto-terminal translate "$@"
}

# Alternative command
ask() {
    auto "$@"
}

# Advanced: Command-not-found handler
# This intercepts unknown commands and tries to translate them
command_not_found_handler() {
    local cmd="$1"
    shift
    local full_command="$cmd $@"

    # Check if this looks like natural language
    if [[ "$full_command" =~ ^(what|how|show|list|find|get|display|tell|where)[[:space:]] ]] || \
       [[ "$full_command" =~ \?$ ]]; then
        print "🤔 Command not found, trying natural language translation..."
        auto-terminal translate "$full_command"
        return $?
    else
        # Use default error message
        print "zsh: command not found: $cmd" >&2
        return 127
    fi
}

# Print helper message on first load
if [[ -z "$AUTO_TERMINAL_LOADED" ]]; then
    export AUTO_TERMINAL_LOADED=1
    print "✨ Auto-Terminal loaded!"
    print "   Use: auto <natural language>"
    print "   Example: auto show me the last 10 commits"
    print ""
    print "   💡 Tip: Unknown commands that look like questions will auto-translate!"
fi
