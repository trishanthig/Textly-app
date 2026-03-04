from langchain_community.llms import Ollama  #import
import json

class GrammarModel:
    def __init__(self):
        self.llm = Ollama(model="llama3.2", format="json")

    def correct(self, text: str):
        prompt = (
            "You are a grammar expert. Analyze the following sentence for **all** grammar, punctuation, or style mistakes. Return the full sentence mistake and and in response it should have the correct full sentence and in reason you should give the correct reason !!what is the mistake . Give a good response and make sure to give a well enhanced response to the querie i have given to you"
            "Return a JSON **list**, with each item like:\n"
            "[{\"incorrect\": \"...\", \"correct\": \"...\", \"reason\": \"...\"}]\n"
            "If there's only one issue, return a list with one object. If no issues, return [].\n\n"
            f"Sentence: \"{text}\""
        )

        try:
            response = self.llm.invoke(prompt)
            print(" Raw model response:", response)

            if isinstance(response, str):
                response = json.loads(response)

            if isinstance(response, dict):
                return [response]  #  Wrap single object

            if isinstance(response, list) and all(isinstance(item, dict) for item in response):
                return response

            print(" Some items are not dicts, ignoring.")
            return []

        except Exception as e:
            print(" JSON error:", e)
            return []
