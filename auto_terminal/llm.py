"""
LLM integration for translating natural language to shell commands.
Supports Ollama for free local inference.
"""
import json
import requests
from typing import Optional, Dict
import platform


class LLMTranslator:
    """Translates natural language to shell commands using LLM."""

    def __init__(self, model: str = "llama3.2:1b", base_url: str = "http://localhost:11434"):
        """
        Initialize the LLM translator.

        Args:
            model: Ollama model name (default: llama3.2)
            base_url: Ollama API base URL
        """
        self.model = model
        self.base_url = base_url
        self.api_url = f"{base_url}/api/generate"

    def _get_system_context(self) -> str:
        """Get system context for the prompt."""
        os_name = platform.system()
        shell_type = "zsh" if os_name == "Darwin" else "bash"

        return f"""You are a shell command translator. Convert natural language to {shell_type} commands.

System: {os_name}
Shell: {shell_type}

Rules:
1. Output ONLY the command, no explanations or markdown
2. Do not include $ or # prompt symbols
3. Use common, safe command patterns
4. For git commands, use standard git syntax
5. If the request is ambiguous, use the most common interpretation
6. Output a single command (you can use pipes, &&, etc.)

Examples:
- "show me the last 10 commits" -> git log --oneline -10
- "list all files" -> ls -la
- "what's my current directory" -> pwd
- "find python files" -> find . -name "*.py"
- "search for TODO in js files" -> grep -r "TODO" --include="*.js"
"""

    def translate(self, natural_language: str) -> Optional[str]:
        """
        Translate natural language to a shell command.

        Args:
            natural_language: User's natural language input

        Returns:
            Translated shell command or None if translation failed
        """
        try:
            prompt = f"{self._get_system_context()}\n\nUser request: {natural_language}\n\nCommand:"

            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,  # Low temperature for more deterministic output
                    "top_p": 0.9,
                }
            }

            response = requests.post(
                self.api_url,
                json=payload,
                timeout=30
            )

            if response.status_code != 200:
                print(f"Error: Ollama API returned status {response.status_code}")
                return None

            result = response.json()
            command = result.get('response', '').strip()

            # Clean up the command
            command = self._clean_command(command)

            return command if command else None

        except requests.exceptions.ConnectionError:
            print("Error: Could not connect to Ollama. Is it running?")
            print("Start Ollama with: ollama serve")
            return None
        except requests.exceptions.Timeout:
            print("Error: Request to Ollama timed out")
            return None
        except Exception as e:
            print(f"Error translating command: {e}")
            return None

    def _clean_command(self, command: str) -> str:
        """
        Clean up the LLM output to extract just the command.

        Args:
            command: Raw LLM output

        Returns:
            Cleaned command string
        """
        # Remove markdown code blocks
        if command.startswith('```'):
            lines = command.split('\n')
            # Remove first and last lines if they're markdown markers
            if lines[0].startswith('```'):
                lines = lines[1:]
            if lines and lines[-1].startswith('```'):
                lines = lines[:-1]
            command = '\n'.join(lines).strip()

        # Remove backticks
        command = command.strip('`')

        # Remove prompt symbols
        for prefix in ['$ ', '# ', '> ']:
            if command.startswith(prefix):
                command = command[len(prefix):]

        # Take only the first line if there are multiple
        command = command.split('\n')[0].strip()

        return command

    def check_connection(self) -> bool:
        """
        Check if Ollama is running and accessible.

        Returns:
            True if Ollama is accessible, False otherwise
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False

    def get_available_models(self) -> list:
        """
        Get list of available Ollama models.

        Returns:
            List of model names
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return [model['name'] for model in data.get('models', [])]
            return []
        except:
            return []
