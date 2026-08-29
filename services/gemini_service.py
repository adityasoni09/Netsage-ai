from typing import Optional

from google import genai
from google.genai import types

from config import Config


class GeminiService:

    def __init__(self):
        self.client = None

        if Config.GEMINI_API_KEY:
            try:
                self.client = genai.Client(
                    api_key=Config.GEMINI_API_KEY
                )
            except Exception:
                self.client = None

    def is_available(self) -> bool:
        return self.client is not None

    def analyze(self, network_data: dict) -> Optional[str]:
        """
        Ask Gemini for a network-focused interpretation.

        Returns None if Gemini is unavailable or fails.
        """

        if not self.client:
            return None

        prompt = f"""
You are NetSage AI, a network monitoring and
troubleshooting assistant.

Analyze the following network measurements:

{network_data}

Provide:

1. Likely issue
2. Possible cause
3. Recommended action
4. Severity

Keep the response concise and technically accurate.
Do not invent measurements that are not provided.
"""

        try:
            response = self.client.models.generate_content(
                model=Config.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.2,
                    max_output_tokens=500
                )
            )

            return response.text

        except Exception:
            return None


gemini_service = GeminiService()