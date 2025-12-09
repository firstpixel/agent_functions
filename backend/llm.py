from openai import OpenAI

class LLMClient:
    def __init__(self, model="qwen3:4b", base_url="http://localhost:11434/v1", api_key="ollama"):
        self.client = OpenAI(base_url=base_url, api_key=api_key)
        self.model = model

    def generate(self, messages, tools=None, stop=None):
        # qwen3:4b supports function calling via Ollama if configured correctly,
        # but for a pure ReAct loop we might want to just use text generation 
        # and parse the output if we want strict ReAct control, 
        # OR use the tool calling API if the model supports it well.
        # The user asked for "reACT model... and with function tolls".
        # Usually ReAct implies the model outputs "Action: tool_name\nAction Input: ...".
        # But modern models support native tool calling.
        # The user said "I want it to have a simple reACT flow".
        # Let's stick to the classic ReAct prompt structure for transparency and "self-improvement" visibility,
        # as it's easier for the agent to "see" its own thought process in the history.
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.1,
            stop=stop
        )
        return response.choices[0].message.content
