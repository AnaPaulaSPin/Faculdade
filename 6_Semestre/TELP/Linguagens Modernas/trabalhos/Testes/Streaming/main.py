
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI


# ==================================================
# 1. CONFIGURAÇÃO DO AMBIENTE
# ==================================================

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError(
        "GOOGLE_API_KEY não encontrada. Verifique seu arquivo .env."
    )


# ==================================================
# 2. CONFIGURAÇÃO DO MODELO
# ==================================================

MODELO = "gemini-3.5-flash-lite"

modelo = ChatGoogleGenerativeAI(
    model=MODELO,
    max_retries=0,
    timeout=60,
)


# ==================================================
# 3. EXTRAÇÃO DO TEXTO DO CHUNK
# ==================================================

def extrair_texto(chunk):
    """
    Extrai o conteúdo textual do chunk.

    O conteúdo pode ser uma string ou uma lista
    de blocos de conteúdo.
    """

    conteudo = chunk.content

    if isinstance(conteudo, str):
        return conteudo

    if isinstance(conteudo, list):

        textos = []

        for bloco in conteudo:

            if isinstance(bloco, dict):
                texto = bloco.get("text")

                if isinstance(texto, str):
                    textos.append(texto)

            else:
                texto = getattr(bloco, "text", None)

                if isinstance(texto, str):
                    textos.append(texto)

        return "".join(textos)

    return ""


# ==================================================
# 4. BUFFER E EXIBIÇÃO PROGRESSIVA
# ==================================================

def exibir_resposta(stream):
    """
    Exibe os pedaços da resposta conforme são recebidos.
    """

    for chunk in stream:

        texto = extrair_texto(chunk)

        if texto:
            print(texto, end="", flush=True)


# ==================================================
# 5. COMUNICAÇÃO COM O MODELO
# ==================================================

def conversar(pergunta):
    print("\nIA: ", end="", flush=True)

    try:

        # Inicia o streaming.
        stream = modelo.stream(pergunta)

        # Exibe os chunks conforme são recebidos.
        exibir_resposta(stream)

        # Indica que a geração terminou normalmente.
        print("\n\n[Resposta concluída]\n")

    except Exception as erro:

        # Informa que a geração foi interrompida.
        print("\n\n[Resposta interrompida]")

        # Mostra o motivo técnico do erro.
        print(f"Motivo: {erro}")



# ==================================================
# 6. INTERAÇÃO COM O USUÁRIO
# ==================================================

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


# ==================================================
# 7. EXECUÇÃO DO PROGRAMA
# ==================================================

if __name__ == "__main__":
    iniciar()
