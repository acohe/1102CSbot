"""Base agent class for all BIA acquisition agents."""

import logging
from typing import Any, Dict, List, Optional
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all acquisition agents."""

    def __init__(self, name: str):
        """
        Initialize base agent.

        Args:
            name: Agent name/identifier
        """
        self.name = name
        self.logger = logging.getLogger(f"{__name__}.{name}")

    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process input and return output.

        Args:
            input_data: Input data dictionary

        Returns:
            Output data dictionary
        """
        pass

    def log_action(self, action: str, details: Optional[Dict] = None):
        """
        Log agent action.

        Args:
            action: Action description
            details: Optional details dictionary
        """
        log_msg = f"[{self.name}] {action}"
        if details:
            log_msg += f" - {details}"
        self.logger.info(log_msg)

    def validate_required_fields(
        self, data: Dict[str, Any], required_fields: List[str]
    ) -> tuple[bool, List[str]]:
        """
        Validate required fields are present.

        Args:
            data: Data dictionary to validate
            required_fields: List of required field names

        Returns:
            Tuple of (is_valid, missing_fields)
        """
        missing = [field for field in required_fields if field not in data or not data[field]]
        return len(missing) == 0, missing
