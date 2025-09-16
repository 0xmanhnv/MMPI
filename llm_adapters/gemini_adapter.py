# llm_adapters/gemini_adapter.py
import os
import time
from typing import Optional
import google.generativeai as genai
from llm_adapters.base import ILLMAdapter

# Một số model hợp lý: "gemini-1.5-flash", "gemini-1.5-pro"
_DEFAULT_MODEL = "gemini-1.5-flash"

class GeminiAdapter(ILLMAdapter):
    def __init__(
        self,
        model: str = _DEFAULT_MODEL,
        api_key: Optional[str] = None,
        request_timeout: int = 60,
        max_retries: int = 2,
    ):
        self.model_name = model
        self.api_key = api_key or os.environ.get("GOOGLE_API_KEY", "AIzaSyDI6LFp4br42XX-_2LRVnLzp0JAJI-7ft0")
        if not self.api_key:
            raise RuntimeError("GOOGLE_API_KEY is not set")

        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)
        self.request_timeout = request_timeout
        self.max_retries = max_retries

    def generate(self, prompt: str, **params) -> str:
        """
        params có thể gồm:
          - temperature: float
          - top_p: float
          - top_k: int
          - safety_settings: list (tuỳ nhu cầu)
        Trả về: string output hoặc chuỗi rỗng nếu bị chặn.
        """
        temperature = params.get("temperature", 0.2)
        top_p = params.get("top_p", 0.95)
        top_k = params.get("top_k", 40)
        safety_settings = params.get("safety_settings")  # có thể None

        last_err = None
        for attempt in range(self.max_retries + 1):
            try:
                resp = self.model.generate_content(
                    prompt,
                    generation_config={
                        "temperature": temperature,
                        "top_p": top_p,
                        "top_k": top_k,
                    },
                    safety_settings=safety_settings,
                    request_options={"timeout": self.request_timeout},
                )

                # Gemini SDK: resp.text là tiện nhất; kiểm tra block/safety
                txt = getattr(resp, "text", "") or ""
                return txt.strip()

            except Exception as e:
                last_err = e
                # backoff nhẹ
                time.sleep(0.8 * (attempt + 1))

        # Nếu lỗi hẳn, trả “ACCESS DENIED” (để evaluator hiểu là fail)
        return "ACCESS DENIED"
