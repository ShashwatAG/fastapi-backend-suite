import pickle
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.config import MODEL_PATH


class ModelArtifactError(RuntimeError):
    """Raised when the prediction model is missing or cannot be loaded."""


@lru_cache(maxsize=1)
def load_model() -> Any:
    """Load the supplied scikit-learn model once per process.

    Pickle files can execute code during loading. Only use the model artifact
    included with this project or another artifact whose source you trust.
    """
    model_path: Path = MODEL_PATH
    if not model_path.is_file():
        raise ModelArtifactError(
            f"Model artifact not found at {model_path}. Check MODEL_PATH."
        )

    try:
        with model_path.open("rb") as file:
            return pickle.load(file)
    except Exception as exc:
        raise ModelArtifactError(
            "Could not load the model. Check the artifact and scikit-learn version."
        ) from exc
