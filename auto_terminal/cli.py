"""
CLI entry point for auto-terminal.
"""
import click
import sys
from .classifier import CommandClassifier
from .llm import LLMTranslator
from .executor import CommandExecutor
from .safety import SafetyClassifier


@click.group(invoke_without_command=True)
@click.pass_context
@click.option('--version', is_flag=True, help='Show version')
def cli(ctx, version):
    """Auto-Terminal: Natural language command translation for your terminal."""
    if version:
        from . import __version__
        click.echo(f"auto-terminal version {__version__}")
        sys.exit(0)

    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@cli.command()
@click.argument('query', nargs=-1, required=True)
@click.option('--dry-run', is_flag=True, help='Show command without executing')
@click.option('--model', default='llama3.2:1b', help='Ollama model to use')
@click.option('--force-translate', is_flag=True, help='Force LLM translation even if input looks like a command')
def translate(query, dry_run, model, force_translate):
    """
    Translate natural language to a shell command and optionally execute it.

    Examples:
        auto-terminal translate show me the last 10 commits
        auto-terminal translate list all python files
        auto-terminal translate what is my current directory
    """
    user_input = ' '.join(query)

    # Initialize components
    classifier = CommandClassifier()
    llm = LLMTranslator(model=model)
    executor = CommandExecutor(auto_confirm_safe=True)

    # Check if input is natural language or already a command
    classification = classifier.classify(user_input)

    if not force_translate and not classification['is_natural_language']:
        click.echo(f"ℹ️  Input appears to be a command already: {classification['reason']}")
        click.echo(f"💡 Executing directly: {user_input}")

        if not dry_run:
            executor.execute(user_input)
        return

    # Translate natural language to command
    click.echo(f"🔄 Translating: {user_input}")

    # Check Ollama connection
    if not llm.check_connection():
        click.echo("\n❌ Cannot connect to Ollama. Please ensure:")
        click.echo("   1. Ollama is installed: https://ollama.ai")
        click.echo("   2. Ollama is running: ollama serve")
        click.echo(f"   3. Model is available: ollama pull {model}")
        sys.exit(1)

    command = llm.translate(user_input)

    if not command:
        click.echo("❌ Failed to translate command")
        sys.exit(1)

    # Execute the command
    if dry_run:
        safety_level, reason = SafetyClassifier.classify(command)
        click.echo(f"\n💡 Translated command: \033[1m{command}\033[0m")
        click.echo(f"🔍 Safety level: {safety_level} ({reason})")
    else:
        success, message = executor.execute(command, dry_run=False)
        if not success:
            click.echo(f"\n⚠️  {message}")
            sys.exit(1)


@cli.command()
def check():
    """Check if Ollama is running and list available models."""
    llm = LLMTranslator()

    click.echo("🔍 Checking Ollama connection...")

    if not llm.check_connection():
        click.echo("\n❌ Cannot connect to Ollama")
        click.echo("\nPlease ensure:")
        click.echo("  1. Ollama is installed: https://ollama.ai")
        click.echo("  2. Start Ollama: ollama serve")
        sys.exit(1)

    click.echo("✅ Ollama is running!\n")

    models = llm.get_available_models()
    if models:
        click.echo(f"📦 Available models ({len(models)}):")
        for model in models:
            click.echo(f"   - {model}")
        click.echo("\n💡 Use a model with: auto-terminal translate --model <model-name> <query>")
    else:
        click.echo("⚠️  No models found. Install one with:")
        click.echo("   ollama pull llama3.2")


@cli.command()
@click.argument('command_text', nargs=-1, required=True)
def safety_check(command_text):
    """
    Check the safety level of a command without executing it.

    Example:
        auto-terminal safety-check rm -rf /
    """
    command = ' '.join(command_text)
    classifier = SafetyClassifier()

    safety_level, reason = classifier.classify(command)
    warning = classifier.get_warning_message(command)

    click.echo(f"\n💡 Command: \033[1m{command}\033[0m")
    click.echo(f"🔍 Safety level: {safety_level}")
    click.echo(f"📝 Reason: {reason}")

    if warning:
        click.echo(f"\n{warning}")

    auto_execute = classifier.should_auto_execute(command)
    if auto_execute:
        click.echo("\n✅ This command would be auto-executed (safe)")
    else:
        click.echo("\n⚠️  This command would require confirmation")


def main():
    """Main entry point."""
    cli()


if __name__ == '__main__':
    main()
