import os
import random
from src.config import USE_LLM, LLM_PROVIDER, LLM_API_KEY

class LLMClient:
    def __init__(self):
        self.enabled = USE_LLM
        self.provider = LLM_PROVIDER
        self.api_key = LLM_API_KEY
        self.client = None
        
        if self.enabled:
            self._setup_client()

    def _setup_client(self):
        try:
            if self.provider == 'openai':
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
            elif self.provider == 'gemini':
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.client = genai.GenerativeModel('gemini-pro')
            else:
                print(f"Unknown LLM Provider: {self.provider}. LLM disabled.")
                self.enabled = False
        except Exception as e:
            print(f"Failed to setup LLM client: {e}. LLM disabled.")
            self.enabled = False

    def generate_text(self, prompt, max_tokens=100, temperature=0.7):
        if not self.enabled:
            return None
        
        try:
            if self.provider == 'openai':
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=max_tokens,
                    temperature=temperature
                )
                return response.choices[0].message.content.strip()
            
            elif self.provider == 'gemini':
                response = self.client.generate_content(
                    prompt, 
                    generation_config=genai.types.GenerationConfig(
                        temperature=temperature,
                        max_output_tokens=max_tokens
                    )
                )
                return response.text.strip()
        
        except Exception as e:
            print(f"LLM Generation Error: {e}")
            return None

    def generate_task_description(self, task_name, context=""):
        prompt = f"Write a realistic, professional, concise description for a task named '{task_name}' in a software company. Context: {context}. Limit to 2-3 sentences."
        return self.generate_text(prompt, max_tokens=150) or "Description placeholder (LLM unavailable)."

    def generate_comment(self, task_name, context=""):
        prompt = f"Write a realistic, short comment on the task '{task_name}'. The comment should be from a team member relevant to a B2B SaaS context. Keep it casual but professional."
        return self.generate_text(prompt, max_tokens=80) or "LGTM (LLM unavailable)."

# Singleton instance
llm_client = LLMClient()
