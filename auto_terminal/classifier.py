"""
Command classifier to detect natural language vs actual shell commands.
"""
import re
from typing import Tuple


class CommandClassifier:
    """Classifies input as either a shell command or natural language."""

    # Common command keywords that suggest it's already a command
    COMMAND_KEYWORDS = {
        'ls', 'cd', 'pwd', 'cat', 'grep', 'find', 'sed', 'awk', 'echo',
        'git', 'npm', 'pip', 'python', 'node', 'docker', 'kubectl',
        'cp', 'mv', 'rm', 'mkdir', 'touch', 'chmod', 'chown',
        'ps', 'top', 'kill', 'curl', 'wget', 'ssh', 'scp',
        'tar', 'zip', 'unzip', 'gzip', 'make', 'gcc', 'java',
        'brew', 'apt', 'yum', 'systemctl', 'service',
    }

    # Patterns that suggest natural language
    NATURAL_LANGUAGE_PATTERNS = [
        r'\b(what|how|show|list|find|get|display|tell)\s+(me|the)',
        r'\b(can you|could you|please|i want|i need)',
        r'\b(last|first|recent|all)\s+\d+',
        r'\?$',  # Ends with question mark
    ]

    @classmethod
    def is_natural_language(cls, user_input: str) -> Tuple[bool, str]:
        """
        Determine if input is natural language or a command.

        Args:
            user_input: The user's input string

        Returns:
            Tuple of (is_natural_language, reason)
        """
        user_input = user_input.strip()

        if not user_input:
            return False, "empty input"

        # Check if it starts with a common command
        first_word = user_input.split()[0].lower()

        # If it starts with ./ or / it's likely a command/path
        if first_word.startswith('./') or first_word.startswith('/'):
            return False, "starts with path"

        # If first word is a known command, it's not natural language
        if first_word in cls.COMMAND_KEYWORDS:
            return False, f"starts with command keyword: {first_word}"

        # Check for pipe operators or redirects (strong command indicators)
        if any(op in user_input for op in ['|', '>', '<', '>>', '&&', '||']):
            return False, "contains shell operators"

        # Check for natural language patterns
        for pattern in cls.NATURAL_LANGUAGE_PATTERNS:
            if re.search(pattern, user_input, re.IGNORECASE):
                return True, f"matches natural language pattern: {pattern}"

        # If it contains multiple words and looks conversational
        words = user_input.split()
        if len(words) >= 4:
            # Check if it contains common question words or conversational words
            conversational_words = {'what', 'how', 'show', 'list', 'find', 'display',
                                   'tell', 'get', 'are', 'is', 'was', 'were', 'the'}
            if any(word.lower() in conversational_words for word in words[:3]):
                return True, "appears conversational with multiple words"

        # Default: if unclear, treat as command (safer default)
        return False, "default to command interpretation"

    @classmethod
    def classify(cls, user_input: str) -> dict:
        """
        Classify the input and return detailed information.

        Returns:
            dict with 'is_natural_language', 'reason', and 'input' keys
        """
        is_nl, reason = cls.is_natural_language(user_input)
        return {
            'is_natural_language': is_nl,
            'reason': reason,
            'input': user_input
        }
