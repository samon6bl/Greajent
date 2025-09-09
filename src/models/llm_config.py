"""LLM model configurations using llama-cpp-python."""

from typing import Optional, Dict, Any, List
from pathlib import Path
from langchain.llms.base import LLM
from langchain.callbacks.manager import CallbackManagerForLLMRun
from llama_cpp import Llama
from loguru import logger

from src.config import settings
from src.utils.errors import ModelError, handle_error


class LlamaCppLLM(LLM):
    """Custom LLM wrapper for llama-cpp-python models."""
    
    model_path: str
    n_ctx: int = 4096
    n_gpu_layers: int = 0
    n_batch: int = 512
    temperature: float = 0.7
    max_tokens: int = 2048
    top_p: float = 0.95
    top_k: int = 40
    repeat_penalty: float = 1.1
    
    _llm: Optional[Llama] = None
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._load_model()
    
    def _load_model(self) -> None:
        """Load the llama-cpp model."""
        try:
            model_path = Path(self.model_path)
            if not model_path.exists():
                raise FileNotFoundError(f"Model file not found: {model_path}")
            
            self._llm = Llama(
                model_path=str(model_path),
                n_ctx=self.n_ctx,
                n_gpu_layers=self.n_gpu_layers,
                n_batch=self.n_batch,
                verbose=False
            )
            logger.info(f"Successfully loaded model: {model_path.name}")
            
        except Exception as e:
            handle_error(e, "model")
    
    @property
    def _llm_type(self) -> str:
        return "llama-cpp"
    
    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs
    ) -> str:
        """Generate response from the model."""
        try:
            if self._llm is None:
                raise ModelError("Model not loaded")
            
            response = self._llm(
                prompt,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                top_p=self.top_p,
                top_k=self.top_k,
                repeat_penalty=self.repeat_penalty,
                stop=stop,
                echo=False
            )
            
            return response["choices"][0]["text"].strip()
            
        except Exception as e:
            handle_error(e, "model")
    
    @property
    def _identifying_params(self) -> Dict[str, Any]:
        return {
            "model_path": self.model_path,
            "n_ctx": self.n_ctx,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }


class ModelManager:
    """Manager for handling different models."""
    
    def __init__(self):
        self.primary_llm: Optional[LlamaCppLLM] = None
        self.reranker: Optional[LlamaCppLLM] = None
        self.embedding_model = None
    
    def initialize_models(self) -> None:
        """Initialize all required models."""
        try:
            # Initialize primary LLM
            self.primary_llm = LlamaCppLLM(
                model_path=settings.MODEL_PATH,
                temperature=settings.TEMPERATURE,
                max_tokens=settings.MAX_TOKENS,
                n_ctx=4096
            )
            
            # Initialize reranker
            self.reranker = LlamaCppLLM(
                model_path=settings.RERANKER_MODEL_PATH,
                temperature=0.3,  # Lower temperature for reranking
                max_tokens=512,
                n_ctx=2048
            )
            
            logger.info("All models initialized successfully")
            
        except Exception as e:
            handle_error(e, "model")
    
    def get_llm(self) -> LlamaCppLLM:
        """Get the primary LLM instance."""
        if self.primary_llm is None:
            raise ModelError("Primary LLM not initialized")
        return self.primary_llm
    
    def get_reranker(self) -> LlamaCppLLM:
        """Get the reranker model instance."""
        if self.reranker is None:
            raise ModelError("Reranker model not initialized")
        return self.reranker


# Global model manager instance
model_manager = ModelManager()
