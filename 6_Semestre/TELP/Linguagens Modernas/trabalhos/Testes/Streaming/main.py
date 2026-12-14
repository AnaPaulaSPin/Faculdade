
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError(
        "GOOGLE_API_KEY não encontrada. Verifique seu arquivo .env."
    )

MODELO = "gemini-3.5-flash-lite"

modelo = ChatGoogleGenerativeAI(
    model=MODELO,
    max_retries=0,
    timeout=60,
)

def conversar(pergunta):
    print("\nIA: ", end="", flush=True)

    try:
        for chunk in modelo.stream(pergunta):
            if chunk.content:
                print(chunk.content, end="", flush=True)

        print("\n")

    except Exception as erro:
        print("\n\nErro ao gerar resposta:")
        print(erro)


def iniciar():
    print("=" * 50)
    print("       ASSISTENTE DE ESTUDOS - STREAMING")
    print("=" * 50)
    print("\nFaça uma pergunta para testar o streaming.")
    print("Digite /sair para encerrar.\n")

    while True:
        pergunta = input("\nVocê: ").strip()

        if not pergunta:
            continue

        if pergunta.lower() == "/sair":
            print("\nEncerrando o teste...")
            break

        conversar(pergunta)


if __name__ == "__main__":
    iniciar()
