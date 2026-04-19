from vector_helper import VectorStoreHelper
from langchain_classic.chains import ConversationalRetrievalChain
from langchain_core.prompts import PromptTemplate

class QAAgent:
    def __init__(self, llm):
        self.llm = llm
        self.vsh = VectorStoreHelper()

    def get_response(self, query, chat_history):
        """
        LangChain Object that allows question-answer between human and LLM.

        Returns:
            ConversationalRetrievalChain: Chatbot conversation chain
        """
        # Create retriever from the ChromaDB instance
        retriever = self.vsh.get_retriever()

        # Define custom templates
        condense_template = "Given the following conversation history and a follow-up user question, \
          rephrase the follow-up question to be a standalone question that can be understood without \
          the chat history. Do not answer the question, just rephrase it.\
          Chat History:\
            {chat_history}\
          Follow-up Question:\
            {question}\
          Standalone Question:"

        qa_template = "You are an assistant for question-answering tasks. \
            Use the following pieces of retrieved context and the provided chat history to answer \
            the question. If the answer is in the context, use it. If the answer is not in the context,\
            use your internal knowledge. If you don't know the answer, say you don't know.\
            Keep the answer concise and conversational.\
            Chat History: \
              {chat_history}\
            Retrieved Context: \
              {context} \
            Question: \
              {question} \
            Answer:"

        CONDENSE_QUESTION_PROMPT = PromptTemplate.from_template(condense_template)
        QA_PROMPT = PromptTemplate.from_template(qa_template)

        qa_chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=retriever,
            condense_question_prompt=CONDENSE_QUESTION_PROMPT,
            combine_docs_chain_kwargs={"prompt": QA_PROMPT},
            get_chat_history=lambda h : h,
            verbose=False
        )
        response = qa_chain.invoke({"question": query, "chat_history": chat_history})
        return response['answer']
