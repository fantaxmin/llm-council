/**
 * Turn a model identifier into a short, readable label.
 * Handles both OpenRouter ("openai/gpt-5.1") and provider-prefixed
 * ("claude:sonnet", "gemini:gemini-2.5-flash", "ollama:llama3.2:latest") ids.
 */
export function modelLabel(model) {
  if (!model) return model;
  if (model.includes('/')) return model.split('/')[1] || model;
  const i = model.indexOf(':');
  return i >= 0 ? model.slice(i + 1) : model;
}
