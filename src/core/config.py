"""
Pipeline Configuration Module - HUMAN WRITTEN

This module provides centralized configuration for all data pipeline components.
It is a shared dependency used by extractors, transformers, and loaders.

BLAST RADIUS NOTICE: Changes to this file affect ALL pipeline components.
Any modification here requires validation across the entire data pipeline.

Dependencies:
- src/extractors/api_extractor.py (imports: get_config, APIConfig)
- src/transformers/normalize.py (imports: get_config, TransformConfig)
- src/loaders/warehouse.py (imports: get_config, DatabaseConfig)

Last Review: 2024-01-15
Owner: Data Platform Team
"""

import os
from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from pathlib import Path
import yaml


@dataclass
class APIConfig:
    """Configuration for API data extraction."""
    base_url: str
    api_key: Optional[str] = None
    timeout: int = 30
    retry_count: int = 3
    retry_delay: float = 1.0
    rate_limit: int = 100  # requests per minute
    headers: Dict[str, str] = field(default_factory=dict)


@dataclass
class TransformConfig:
    """Configuration for data transformation."""
    null_handling: str = "drop"  # drop, fill, error
    date_format: str = "%Y-%m-%d"
    timezone: str = "UTC"
    decimal_precision: int = 2
    string_normalization: bool = True
    dedup_strategy: str = "keep_first"  # keep_first, keep_last, keep_all


@dataclass
class DatabaseConfig:
    """Configuration for database connections."""
    host: str
    port: int
    database: str
    username: str
    password: str
    schema: str = "public"
    pool_size: int = 5
    ssl_mode: str = "require"

    @property
    def connection_string(self) -> str:
        """Generates SQLAlchemy connection string."""
        return (
            f"postgresql://{self.username}:{self.password}"
            f"@{self.host}:{self.port}/{self.database}"
            f"?sslmode={self.ssl_mode}"
        )


@dataclass
class PipelineConfig:
    """Master configuration for the entire pipeline."""
    name: str
    environment: str
    api: APIConfig
    transform: TransformConfig
    database: DatabaseConfig
    logging_level: str = "INFO"
    batch_size: int = 1000
    checkpoint_enabled: bool = True
    checkpoint_interval: int = 100


# Global configuration instance
_config: Optional[PipelineConfig] = None


def load_config(config_path: Optional[str] = None) -> PipelineConfig:
    """
    Loads pipeline configuration from YAML file or environment variables.

    Priority:
    1. Environment variables (override file values)
    2. Config file (if provided)
    3. Default values
    """
    global _config

    config_dict = {}

    # Load from file if provided
    if config_path:
        path = Path(config_path)
        if path.exists():
            with open(path) as f:
                config_dict = yaml.safe_load(f) or {}

    # Build configuration with environment variable overrides
    api_config = APIConfig(
        base_url=os.getenv("PIPELINE_API_URL", config_dict.get("api", {}).get("base_url", "https://api.example.com")),
        api_key=os.getenv("PIPELINE_API_KEY", config_dict.get("api", {}).get("api_key")),
        timeout=int(os.getenv("PIPELINE_API_TIMEOUT", config_dict.get("api", {}).get("timeout", 30))),
    )

    transform_config = TransformConfig(
        null_handling=os.getenv("PIPELINE_NULL_HANDLING", config_dict.get("transform", {}).get("null_handling", "drop")),
        date_format=config_dict.get("transform", {}).get("date_format", "%Y-%m-%d"),
        timezone=os.getenv("PIPELINE_TIMEZONE", config_dict.get("transform", {}).get("timezone", "UTC")),
    )

    db_config = DatabaseConfig(
        host=os.getenv("PIPELINE_DB_HOST", config_dict.get("database", {}).get("host", "localhost")),
        port=int(os.getenv("PIPELINE_DB_PORT", config_dict.get("database", {}).get("port", 5432))),
        database=os.getenv("PIPELINE_DB_NAME", config_dict.get("database", {}).get("database", "warehouse")),
        username=os.getenv("PIPELINE_DB_USER", config_dict.get("database", {}).get("username", "pipeline")),
        password=os.getenv("PIPELINE_DB_PASSWORD", config_dict.get("database", {}).get("password", "")),
        schema=os.getenv("PIPELINE_DB_SCHEMA", config_dict.get("database", {}).get("schema", "public")),
    )

    _config = PipelineConfig(
        name=os.getenv("PIPELINE_NAME", config_dict.get("name", "data-pipeline")),
        environment=os.getenv("PIPELINE_ENV", config_dict.get("environment", "development")),
        api=api_config,
        transform=transform_config,
        database=db_config,
        logging_level=os.getenv("PIPELINE_LOG_LEVEL", config_dict.get("logging_level", "INFO")),
        batch_size=int(os.getenv("PIPELINE_BATCH_SIZE", config_dict.get("batch_size", 1000))),
    )

    return _config


def get_config() -> PipelineConfig:
    """Returns the current pipeline configuration, loading defaults if needed."""
    global _config
    if _config is None:
        _config = load_config()
    return _config


def reset_config() -> None:
    """Resets configuration to force reload on next access."""
    global _config
    _config = None
