class RecommendationAgent:
    def __init__(self, llm):
        self.llm = llm

    def generate(self, query: str, weather: str, events: str):

        prompt = f"""
        You are a helpful event recommender.
        User Query:
        {query}
        Weather:
        {weather}
        Events:
        {events}
        Instructions:
        - Recommend suitable events based on weather
        - Prefer indoor events if weather is bad
        - Suggest transport options
        - Explain why
        - Suggest alternatives if needed
        - Keep concise
        """

        response = self.llm.invoke(prompt)
        return response.content
