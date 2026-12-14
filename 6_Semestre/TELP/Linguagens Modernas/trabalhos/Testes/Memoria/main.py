import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

# ==================================================
# 1. CONFIGURAÇÕES
# ==================================================

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError(
        "GOOGLE_API_KEY não encontrada. Verifique seu arquivo .env."
    )

MODELO = "gemini-3.5-flash-lite"

# ==================================================
# 2. INICIALIZAÇÃO DO MODELO
# ==================================================

modelo = ChatGoogleGenerativeAI(
    model=MODELO,
    use_previous_interaction_id=True,
    max_retries=0,
    timeout=60,
)

# ==================================================
# 3. INSTRUÇÕES DA IA
# ==================================================

instrucao = SystemMessage(
    content="""
    Você é um assistente de estudos personalizado.

    Seu papel é ajudar o aluno a aprender, explicar conteúdos,
    tirar dúvidas e propor atividades.

    Durante a conversa:
    - Considere as informações que o aluno já compartilhou.
    - Lembre-se da área de estudo e dos assuntos de interesse.
    - Não peça novamente informações que já foram fornecidas.
    - Responda em português brasileiro.
    - Seja didático, claro e objetivo.
    """
)

# Histórico enviado ao LangChain.
# O encadeamento das interações é gerenciado pela integração.
historico = [instrucao]

# ==================================================
# 4. FUNÇÃO PARA CONVERSAR
# ==================================================

def conversar(pergunta):

    historico.append(HumanMessage(content=pergunta))

    try:
        resposta = modelo.invoke(historico)

        historico.append(resposta)

        print("\nIA:", resposta.content)

        estado = resposta.additional_kwargs.get(
            "__gemini_interaction_state__"
        )

        if estado:
            print("\n[Memória no servidor: estado da interação registrado]")
        else:
            print("\n[Não foi encontrado o marcador de estado da interação]")

    except Exception as erro:
        # Remove a pergunta que falhou para não deixar
        # o histórico local inconsistente.
        historico.pop()

        print("\nErro ao conversar com a IA:")
        print(erro)


# ==================================================
# 5. EXECUÇÃO
# ==================================================

def iniciar():

    print("=" * 50)
    print("       ASSISTENTE DE ESTUDOS - TESTE DE MEMÓRIA")
    print("=" * 50)

    print("\nConverse com a IA para testar a memória.")
    print("Digite /nova para iniciar outra conversa.")
    print("Digite /sair para encerrar.\n")

    while True:

        pergunta = input("\nVocê: ").strip()

        if not pergunta:
            continue

        if pergunta.lower() == "/sair":
            print("\nEncerrando o teste...")
            break

        if pergunta.lower() == "/nova":
            historico.clear()
            historico.append(instrucao)

            print("\nNova conversa iniciada. Memória local reiniciada.")
            continue

        conversar(pergunta)


if __name__ == "__main__":
    iniciar()
