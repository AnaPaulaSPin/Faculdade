
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

modelo = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    max_retries=1,
    timeout=30
)

print("Testando conexão com Gemini...")

try:
    resposta = modelo.invoke(
        "Responda apenas: Conexão funcionando!"
    )
    print("Resposta:", resposta.content)

except Exception as erro:
    print("Erro na conexão:")
    print(type(erro).__name__, erro)
