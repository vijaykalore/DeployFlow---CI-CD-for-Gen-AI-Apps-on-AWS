from __future__ import annotations

class LangChainApp:
    def __init__(self):
        # Lazy load or stub. Real impl would import LangChain and load model/chain
        self._loaded = False

    def load_model(self):
        self._loaded = True

    def generate_response(self, prompt: str) -> str:
        if not self._loaded:
            self.load_model()
        # Stub generation
        return f"Echo: {prompt}"
