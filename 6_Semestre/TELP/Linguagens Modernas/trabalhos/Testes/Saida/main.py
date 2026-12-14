
import os

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError(
        "GOOGLE_API_KEY não encontrada. Verifique seu arquivo .env."
    )


# ==================================================
# 2. DEFINIÇÃO DA ESTRUTURA DE DADOS
# ==================================================
# Criamos uma classe que representa uma questão de estudo.
# BaseModel é disponibilizado pelo Pydantic.
class Questao(BaseModel):

    # Cada atributo representa um campo da questão.
    # Field permite adicionar descrições aos campos.
    pergunta: str = Field(
        description="Enunciado da questão."
    )

    alternativas: list[str] = Field(
        description="Lista contendo quatro alternativas."
    )

    resposta_correta: str = Field(
        description="Letra da alternativa correta: A, B, C ou D."
    )

    explicacao: str = Field(
        description="Explicação do motivo da alternativa estar correta."
    )


# ==================================================
# 3. CONFIGURAÇÃO DO MODELO
# ==================================================

MODELO = "gemini-3.5-flash-lite"

# Inicializa o modelo Gemini.
modelo = ChatGoogleGenerativeAI(
    model=MODELO,
    max_retries=0,
    timeout=60,
)

# Associa o modelo à estrutura definida pelo Pydantic.
# A partir dessa configuração, esperamos uma saída
# que siga os campos definidos na classe Questao.
modelo_estruturado = modelo.with_structured_output(Questao)


# ==================================================
# 4. GERAÇÃO DA QUESTÃO
# ==================================================

def gerar_questao(assunto):
    """
    Solicita ao Gemini uma questão sobre o assunto informado
    e recebe o resultado seguindo a estrutura Questao.
    """

    # Define a instrução enviada ao modelo.
    instrucao = f"""
    Crie uma questão de múltipla escolha para um aluno
    que está estudando o seguinte assunto: {assunto}.

    A questão deve possuir:
    - Um enunciado claro.
    - Quatro alternativas identificadas de A até D.
    - Apenas uma alternativa correta.
    - Uma explicação didática da resposta correta.

    A resposta deve seguir a estrutura solicitada.
    """

    # invoke() executa a chamada e aguarda o resultado completo.
    # O resultado será processado conforme a estrutura Questao.
    questao = modelo_estruturado.invoke(instrucao)

    return questao


# ==================================================
# 5. EXIBIÇÃO DO RESULTADO
# ==================================================

def exibir_questao(questao):
    """
    Recebe o objeto Questao e exibe seus campos
    individualmente no terminal.
    """

    print("\n" + "=" * 50)
    print("          QUESTÃO GERADA PELA IA")
    print("=" * 50)

    # Acessamos cada campo do objeto utilizando seu atributo.
    print(f"\nPergunta: {questao.pergunta}")

    print("\nAlternativas:")

    # Percorre a lista de alternativas.
    for indice, alternativa in enumerate(questao.alternativas):

        # Converte o índice em uma letra: A, B, C ou D.
        letra = chr(65 + indice)

        print(f"{alternativa}")

    print(f"\nResposta correta: {questao.resposta_correta}")

    print(f"\nExplicação: {questao.explicacao}")

    print("\n" + "=" * 50)
    
    print(questao)
    
    print("\n" + "=" * 50)


# ==================================================
# 6. INTERAÇÃO COM O USUÁRIO
# ==================================================

def iniciar():

    print("=" * 50)
    print("       ASSISTENTE DE ESTUDOS - SAÍDA ESTRUTURADA")
    print("=" * 50)

    print("\nDigite um assunto para gerar uma questão.")
    print("Digite /sair para encerrar.\n")

    while True:

        assunto = input("\nAssunto: ").strip()

        if not assunto:
            continue

        if assunto.lower() == "/sair":
            print("\nEncerrando o teste...")
            break

        try:

            # Solicita a geração da questão.
            questao = gerar_questao(assunto)

            # Exibe os dados recebidos.
            exibir_questao(questao)

        except Exception as erro:

            # Trata possíveis erros na comunicação com o Gemini
            # ou no processamento da saída estruturada.
            print("\nErro ao gerar questão:")
            print(erro)


# ==================================================
# 7. EXECUÇÃO DO PROGRAMA
# ==================================================

if __name__ == "__main__":
    iniciar()
