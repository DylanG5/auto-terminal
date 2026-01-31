"""
Command execution engine with safety checks and confirmation prompts.
"""
import subprocess
import sys
from typing import Optional, Tuple
from .safety import SafetyClassifier


class CommandExecutor:
    """Executes shell commands with safety checks."""

    def __init__(self, auto_confirm_safe: bool = True):
        """
        Initialize the executor.

        Args:
            auto_confirm_safe: If True, auto-execute safe commands without prompting
        """
        self.auto_confirm_safe = auto_confirm_safe
        self.safety_classifier = SafetyClassifier()

    def execute(self, command: str, dry_run: bool = False) -> Tuple[bool, str]:
        """
        Execute a shell command with safety checks.

        Args:
            command: The command to execute
            dry_run: If True, only show what would be executed

        Returns:
            Tuple of (success, output/error_message)
        """
        if not command or not command.strip():
            return False, "Empty command"

        command = command.strip()

        # Check safety
        safety_level, reason = self.safety_classifier.classify(command)

        # Display the command
        print(f"\n💡 Command: \033[1m{command}\033[0m")

        if dry_run:
            print(f"🔍 Safety: {safety_level} ({reason})")
            return True, "Dry run - command not executed"

        # Auto-execute safe commands or prompt for confirmation
        should_execute = False

        if safety_level == 'safe' and self.auto_confirm_safe:
            should_execute = True
        else:
            # Show warning if dangerous
            warning = self.safety_classifier.get_warning_message(command)
            if warning:
                print(f"\n{warning}")

            # Prompt for confirmation
            should_execute = self._prompt_confirmation()

        if not should_execute:
            return False, "Execution cancelled by user"

        # Execute the command
        return self._run_command(command)

    def _prompt_confirmation(self) -> bool:
        """
        Prompt user for confirmation.

        Returns:
            True if user confirms, False otherwise
        """
        try:
            response = input("\n❓ Execute this command? [y/N]: ").strip().lower()
            return response in ['y', 'yes']
        except (KeyboardInterrupt, EOFError):
            print()
            return False

    def _run_command(self, command: str) -> Tuple[bool, str]:
        """
        Run the shell command.

        Args:
            command: Command to run

        Returns:
            Tuple of (success, output)
        """
        try:
            print()  # Blank line before output
            print("─" * 60)

            # Execute command in shell
            result = subprocess.run(
                command,
                shell=True,
                capture_output=False,  # Show output in real-time
                text=True
            )

            print("─" * 60)

            if result.returncode == 0:
                return True, f"Command completed successfully (exit code: 0)"
            else:
                return False, f"Command failed with exit code: {result.returncode}"

        except KeyboardInterrupt:
            print("\n\n⚠️  Command interrupted by user")
            return False, "Command interrupted"
        except Exception as e:
            error_msg = f"Error executing command: {e}"
            print(f"\n❌ {error_msg}")
            return False, error_msg

    def execute_with_capture(self, command: str) -> Tuple[bool, str, str]:
        """
        Execute a command and capture its output.

        Args:
            command: Command to execute

        Returns:
            Tuple of (success, stdout, stderr)
        """
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )

            return (
                result.returncode == 0,
                result.stdout,
                result.stderr
            )
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out after 30 seconds"
        except Exception as e:
            return False, "", str(e)
