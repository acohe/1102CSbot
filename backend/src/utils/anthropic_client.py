"""Anthropic Claude API client wrapper."""

import logging
from typing import Any, Optional

import anthropic
from anthropic import Anthropic

from config.development import settings

logger = logging.getLogger(__name__)


class AnthropicClient:
    """Wrapper for Anthropic Claude API."""

    def __init__(self):
        """Initialize Anthropic client."""
        self.client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.ANTHROPIC_MODEL
        self.max_tokens = settings.ANTHROPIC_MAX_TOKENS
        self.temperature = settings.ANTHROPIC_TEMPERATURE

    def generate_text(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> str:
        """
        Generate text using Claude.

        Args:
            prompt: User prompt
            system_prompt: System prompt for context
            max_tokens: Maximum tokens to generate
            temperature: Temperature for randomness

        Returns:
            Generated text
        """
        try:
            messages = [{"role": "user", "content": prompt}]

            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens or self.max_tokens,
                temperature=temperature or self.temperature,
                system=system_prompt or "",
                messages=messages,
            )

            return response.content[0].text

        except Exception as e:
            logger.error(f"Error generating text with Claude: {e}")
            raise

    def generate_structured_output(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        response_format: Optional[dict] = None,
    ) -> dict:
        """
        Generate structured output (JSON) using Claude.

        Args:
            prompt: User prompt
            system_prompt: System prompt
            response_format: Expected JSON schema

        Returns:
            Parsed JSON response
        """
        try:
            # Add instruction for JSON format
            json_prompt = f"{prompt}\n\nPlease respond with valid JSON only."

            if response_format:
                json_prompt += f"\n\nExpected format:\n{response_format}"

            response_text = self.generate_text(
                prompt=json_prompt,
                system_prompt=system_prompt,
            )

            # Extract JSON from response
            import json
            # Try to find JSON in response
            start_idx = response_text.find("{")
            end_idx = response_text.rfind("}") + 1

            if start_idx >= 0 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # Try parsing entire response
                return json.loads(response_text)

        except Exception as e:
            logger.error(f"Error generating structured output: {e}")
            raise

    def chat(
        self,
        messages: list[dict],
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Chat with Claude using conversation history.

        Args:
            messages: List of message dicts with 'role' and 'content'
            system_prompt: System prompt
            max_tokens: Maximum tokens

        Returns:
            Claude's response
        """
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens or self.max_tokens,
                temperature=self.temperature,
                system=system_prompt or "",
                messages=messages,
            )

            return response.content[0].text

        except Exception as e:
            logger.error(f"Error in chat: {e}")
            raise


# Global instance
claude_client = AnthropicClient()
