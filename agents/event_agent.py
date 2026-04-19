from db_helper import get_schema, execute_query, format_events

class EventAgent:
    def __init__(self, llm):
        self.llm = llm

    def generate_sql(self, query: str) -> str:
        schema = get_schema()

        prompt = f"""
                    You are a SQL expert.
                    
                    Schema:
                    {schema}
                    
                    User Query: {query}
                    
                    Rules:
                    - Return ONLY SQL
                    - No explanation
                    - No markdown
                    - Only SELECT queries
                    """

        response = self.llm.invoke(prompt)
        sql = response.content.strip()

        # Clean SQL
        sql = sql.replace("```sql", "").replace("```", "").strip()
        if ";" in sql:
            sql = sql.split(";")[0]

        return sql

    def get_events(self, query: str):
        sql = self.generate_sql(query)
        events = execute_query(sql)
        return format_events(events=events)
