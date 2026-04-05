import yaml
import logging
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


# ----------------------------
# YAML MODELS
# ----------------------------

class AppConfig(BaseModel):
    name: str
    debug: bool


class LLMConfig(BaseModel):
    model_name: str
    temperature: float
    max_tokens: int


class PathsConfig(BaseModel):
    log_dir: Path
    pdf_dir: Path
    images_dir: Path
    output_dir: Path

class ParserConfig(BaseModel):
    batch_size: int

class LoggingConfig(BaseModel):
    level: str
    format: str


class YAMLConfig(BaseModel):
    app: AppConfig
    llm: LLMConfig
    paths: PathsConfig
    logging: LoggingConfig
    parser: ParserConfig


# ----------------------------
# SETTINGS
# ----------------------------

class Settings(BaseSettings):
    # ENV (secrets)
    api_key: str = Field(..., alias="GOOGLE_API_KEY")

    # YAML config
    config: YAMLConfig | None = None

    class Config:
        env_file = ".env"

    # ----------------------------
    # LOAD YAML
    # ----------------------------
    def load_yaml(self, path: str = "config.yaml"):
        with open(path, "r") as f:
            data = yaml.safe_load(f)

        self.config = YAMLConfig(**data)

        # Ensure directories exist
        self._create_dirs()

    # ----------------------------
    # CREATE DIRECTORIES
    # ----------------------------
    def _create_dirs(self):
        paths = self.config.paths

        paths.log_dir.mkdir(parents=True, exist_ok=True)
        paths.pdf_dir.mkdir(parents=True, exist_ok=True)
        paths.images_dir.mkdir(parents=True, exist_ok=True)
        paths.output_dir.mkdir(parents=True, exist_ok=True)

    # ----------------------------
    # SETUP LOGGING
    # ----------------------------
    def setup_logging(self):
        log_cfg = self.config.logging
        log_dir = self.config.paths.log_dir

        # Dynamic log file name
        log_file = log_dir / f"{datetime.now().strftime('%Y-%m-%d')}.log"

        logging.basicConfig(
            level=getattr(logging, log_cfg.level),
            format=log_cfg.format,
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()  # console logs
            ]
        )

        logging.info(f"Logging initialized. File: {log_file}")


# ----------------------------
# INIT
# ----------------------------

settings = Settings()
settings.load_yaml()
settings.setup_logging()