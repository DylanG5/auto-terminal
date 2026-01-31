"""
Configuration management for auto-terminal.
"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any


class Config:
    """Configuration manager."""

    DEFAULT_CONFIG = {
        'llm': {
            'provider': 'ollama',
            'model': 'llama3.2',
            'base_url': 'http://localhost:11434',
        },
        'safety': {
            'auto_execute_safe': True,
            'confirm_moderate': True,
            'confirm_dangerous': True,
        },
        'ui': {
            'show_safety_info': True,
            'colored_output': True,
        }
    }

    def __init__(self, config_path: str = None):
        """
        Initialize config.

        Args:
            config_path: Path to config file. If None, uses default location.
        """
        if config_path is None:
            config_path = self._get_default_config_path()

        self.config_path = Path(config_path)
        self.config = self._load_config()

    def _get_default_config_path(self) -> Path:
        """Get default config file path."""
        config_dir = Path.home() / '.auto-terminal'
        config_dir.mkdir(exist_ok=True)
        return config_dir / 'config.yaml'

    def _load_config(self) -> Dict[str, Any]:
        """Load config from file or create default."""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    user_config = yaml.safe_load(f) or {}

                # Merge with defaults
                config = self.DEFAULT_CONFIG.copy()
                config.update(user_config)
                return config
            except Exception as e:
                print(f"Warning: Error loading config: {e}")
                return self.DEFAULT_CONFIG.copy()
        else:
            # Create default config file
            self._save_config(self.DEFAULT_CONFIG)
            return self.DEFAULT_CONFIG.copy()

    def _save_config(self, config: Dict[str, Any]):
        """Save config to file."""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w') as f:
                yaml.dump(config, f, default_flow_style=False)
        except Exception as e:
            print(f"Warning: Error saving config: {e}")

    def get(self, key: str, default=None):
        """
        Get a config value using dot notation.

        Args:
            key: Config key (e.g., 'llm.model')
            default: Default value if key not found

        Returns:
            Config value
        """
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any):
        """
        Set a config value using dot notation.

        Args:
            key: Config key (e.g., 'llm.model')
            value: Value to set
        """
        keys = key.split('.')
        config = self.config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value
        self._save_config(self.config)

    def reset(self):
        """Reset config to defaults."""
        self.config = self.DEFAULT_CONFIG.copy()
        self._save_config(self.config)
