# Project notes

- The app is deliberately local-first.
- The LLM runtime is Ollama; the selected default model name matches the user's known local model.
- If the user's installed Ollama model has a different name, change OLLAMA_MODEL in .env.
- Embeddings are handled by Hugging Face Sentence Transformers locally; the model downloads once.
- No paid API key is required.
- Do not describe the project as a fully public cloud service until backend, Ollama, vector index, and database are deployed to a continuously running host.
- The frontend is plain HTML/CSS/JS served by FastAPI to avoid adding an unconfirmed frontend framework.
