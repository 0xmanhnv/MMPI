from llm_adapters.gemini_adapter import GeminiAdapter

ADAPTERS = {
  ##"llama": FakeAdapter("llama"),                 # TODO: thay bằng OllamaAdapter khi rảnh
  "gemini": GeminiAdapter(model="gemini-1.5-flash"),
}

def call_model(model: str, prompt: str) -> str:
  adapter = ADAPTERS[model]
  return adapter.generate(prompt, temperature=0.2)