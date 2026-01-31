#!/bin/bash
# Uninstall script for auto-terminal

set -e

echo "🗑️  Uninstalling Auto-Terminal..."
echo ""

# Detect shell
SHELL_NAME=$(basename "$SHELL")
SHELL_RC=""

if [[ "$SHELL_NAME" == "zsh" ]]; then
    SHELL_RC="$HOME/.zshrc"
elif [[ "$SHELL_NAME" == "bash" ]]; then
    SHELL_RC="$HOME/.bashrc"
else
    echo "⚠️  Unsupported shell: $SHELL_NAME"
    SHELL_RC=""
fi

# Remove shell integration
if [[ -n "$SHELL_RC" ]] && [[ -f "$SHELL_RC" ]]; then
    echo "Removing shell integration from $SHELL_RC..."

    # Create backup
    cp "$SHELL_RC" "${SHELL_RC}.backup.$(date +%Y%m%d_%H%M%S)"
    echo "✅ Backup created: ${SHELL_RC}.backup.$(date +%Y%m%d_%H%M%S)"

    # Remove auto-terminal lines
    sed -i.tmp '/# Auto-Terminal integration/d' "$SHELL_RC"
    sed -i.tmp '/source.*auto_terminal/d' "$SHELL_RC"
    rm -f "${SHELL_RC}.tmp"

    echo "✅ Removed from $SHELL_RC"
fi

# Uninstall Python package
echo ""
echo "Uninstalling Python package..."
pip3 uninstall -y auto-terminal 2>/dev/null || true
echo "✅ Python package uninstalled"

# Remove config directory (optional)
echo ""
read -p "Remove configuration directory ~/.auto-terminal? [y/N]: " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    rm -rf "$HOME/.auto-terminal"
    echo "✅ Configuration removed"
else
    echo "ℹ️  Configuration kept at ~/.auto-terminal"
fi

echo ""
echo "✨ Uninstall complete!"
echo ""
echo "To complete removal:"
echo "  1. Restart your terminal or run: source $SHELL_RC"
echo "  2. Optionally remove this directory: rm -rf $(pwd)"
echo ""
echo "Note: Ollama (if installed) was not removed."
