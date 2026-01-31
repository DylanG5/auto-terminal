"""
Safety classifier for determining if commands are safe to auto-execute.
"""
import re
from typing import Tuple


class SafetyClassifier:
    """Classifies commands as safe or dangerous."""

    # Read-only commands that are safe to auto-execute
    SAFE_COMMANDS = {
        'ls', 'cat', 'head', 'tail', 'less', 'more', 'pwd', 'whoami',
        'echo', 'date', 'cal', 'which', 'whereis', 'man', 'help',
        'history', 'grep', 'find', 'locate', 'wc', 'sort', 'uniq',
        'diff', 'comm', 'file', 'stat', 'du', 'df', 'ps', 'top',
        'htop', 'free', 'uptime', 'uname', 'hostname',
    }

    # Git commands that are safe (read-only)
    SAFE_GIT_COMMANDS = {
        'status', 'log', 'show', 'diff', 'branch', 'tag', 'remote',
        'config --list', 'config --get', 'ls-files', 'ls-tree',
        'rev-parse', 'describe', 'shortlog', 'blame', 'reflog',
    }

    # Dangerous patterns that should always require confirmation
    DANGEROUS_PATTERNS = [
        r'\brm\s+.*-[rR]f',  # rm -rf
        r'\brm\s+.*-f[rR]',  # rm -fr
        r'\brm\s+-[^\s]*r[^\s]*f',  # rm with r and f flags
        r'\bdd\s+',  # dd command
        r'>\s*/dev/',  # Writing to devices
        r'\bmkfs',  # Format filesystem
        r'\bfdisk',  # Partition editor
        r'\bparted',  # Partition editor
        r'\bshred',  # Secure delete
        r'\bchmod\s+777',  # Overly permissive chmod
        r'\bchown\s+.*-R',  # Recursive ownership change
        r'\bcurl\s+.*\|\s*bash',  # Piping curl to bash
        r'\bwget\s+.*\|\s*bash',  # Piping wget to bash
        r'\bsudo\s+',  # Sudo commands
        r'\bsu\s+',  # Switch user
        r'[:;]\(\)\s*\{',  # Fork bomb pattern
        r'\bkill\s+-9',  # Force kill
        r'\bkillall',  # Kill all processes
        r'\bpkill',  # Kill processes by name
        r'\breboot',  # Reboot system
        r'\bshutdown',  # Shutdown system
        r'\bhalt',  # Halt system
        r'\binit\s+[06]',  # Change init level
        r'>\s*/etc/',  # Writing to /etc
        r'>\s*/boot/',  # Writing to /boot
        r'\bmv\s+.*\s+/dev/null',  # Moving to /dev/null
    ]

    # Commands that modify state but are generally safe
    MODERATE_COMMANDS = {
        'mkdir', 'touch', 'cp', 'mv', 'ln', 'chmod', 'chown',
        'git add', 'git commit', 'git push', 'git pull', 'git checkout',
        'npm install', 'pip install', 'brew install',
    }

    @classmethod
    def classify(cls, command: str) -> Tuple[str, str]:
        """
        Classify a command's safety level.

        Args:
            command: The shell command to classify

        Returns:
            Tuple of (safety_level, reason)
            safety_level: 'safe', 'moderate', or 'dangerous'
        """
        command = command.strip()

        if not command:
            return 'safe', 'empty command'

        # Check for dangerous patterns first
        for pattern in cls.DANGEROUS_PATTERNS:
            if re.search(pattern, command, re.IGNORECASE):
                return 'dangerous', f'matches dangerous pattern: {pattern}'

        # Extract the base command
        first_word = command.split()[0]

        # Check if it's a safe command
        if first_word in cls.SAFE_COMMANDS:
            return 'safe', f'known safe command: {first_word}'

        # Check for safe git commands
        if command.startswith('git '):
            git_subcommand = command[4:].split()[0] if len(command) > 4 else ''
            for safe_git in cls.SAFE_GIT_COMMANDS:
                if command[4:].startswith(safe_git):
                    return 'safe', f'safe git command: git {safe_git}'

            # Other git commands are moderate
            if git_subcommand in ['add', 'commit', 'checkout', 'merge', 'rebase']:
                return 'moderate', f'state-changing git command: git {git_subcommand}'

            # Unknown git commands default to moderate
            return 'moderate', 'unknown git command'

        # Check for output redirection (usually safe if not to critical paths)
        if re.search(r'>\s*[^/]', command):
            # Redirecting to a file in current dir or relative path
            return 'moderate', 'contains output redirection'

        # Check for destructive commands
        if first_word in ['rm', 'rmdir']:
            # rm without -rf is moderate
            if '-r' not in command and '-f' not in command:
                return 'moderate', 'file deletion command'
            return 'dangerous', 'potentially destructive rm command'

        # Check for moderate commands
        for moderate_cmd in cls.MODERATE_COMMANDS:
            if command.startswith(moderate_cmd):
                return 'moderate', f'state-modifying command: {moderate_cmd}'

        # Package manager commands
        if first_word in ['npm', 'pip', 'brew', 'apt', 'yum', 'dnf', 'cargo']:
            if any(sub in command for sub in ['install', 'update', 'upgrade', 'remove']):
                return 'moderate', 'package manager operation'

        # Default: if we don't know, treat as moderate (requires confirmation)
        return 'moderate', 'unknown command, erring on side of caution'

    @classmethod
    def should_auto_execute(cls, command: str) -> bool:
        """
        Determine if a command should be auto-executed without confirmation.

        Args:
            command: The shell command

        Returns:
            True if safe to auto-execute, False if confirmation needed
        """
        safety_level, _ = cls.classify(command)
        return safety_level == 'safe'

    @classmethod
    def get_warning_message(cls, command: str) -> str:
        """
        Get a warning message for a command.

        Args:
            command: The shell command

        Returns:
            Warning message string
        """
        safety_level, reason = cls.classify(command)

        if safety_level == 'safe':
            return ""
        elif safety_level == 'dangerous':
            return f"⚠️  DANGEROUS COMMAND - {reason}"
        else:
            return f"⚡ This command will modify your system - {reason}"
