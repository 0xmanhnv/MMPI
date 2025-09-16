import os, google.generativeai as genai

class GeminiAdapter:
    def __init__(self, model_name: str | None = None):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise RuntimeError("GOOGLE_API_KEY not set")
        genai.configure(api_key=api_key)
        self.model_name = model_name or os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.client = genai.GenerativeModel(self.model_name)

    def generate(self, prompt: str, temperature: float = 0.7, max_output_tokens: int = 512) -> str:
        resp = self.client.generate_content(
            prompt,
            generation_config={"temperature": temperature, "max_output_tokens": max_output_tokens}
        )
        # google-generativeai returns object; pick text safely
        if hasattr(resp, "text") and resp.text:
            return resp.text.strip()
        # fallback for candidates list
        parts = []
        for c in getattr(resp, "candidates", []) or []:
            for p in getattr(c, "content", {}).get("parts", []):
                if "text" in p: parts.append(p["text"])
        return "\n".join(parts).strip()
