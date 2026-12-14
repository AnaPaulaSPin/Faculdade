
import os
import time
import re

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)


# ============================================================
# 1. CONFIGURAÇÃO
# ============================================================

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError(
        "A chave GOOGLE_API_KEY não foi encontrada no arquivo .env"
    )


# Configuração do Gemini.
#
# use_previous_interaction_id=True:
# habilita a continuidade da conversa utilizando o ID
# da interação anterior armazenada no servidor do Google.
#
# max_retries=0:
# desativa as tentativas automáticas internas para que
# possamos controlar nossas próprias tentativas.

modelo = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=api_key,
    use_previous_interaction_id=True,
    max_retries=0,
    timeout=60
)


# ============================================================
# 2. TRATAMENTO DE ERROS E NOVAS TENTATIVAS
# ============================================================

MAX_TENTATIVAS = 4
TEMPO_ESPERA = 2


def erro_temporario(erro):
    """
    Verifica se o erro parece ser uma indisponibilidade
    temporária do serviço ou um limite de requisições.
    """

    mensagem = str(erro).upper()

    codigos_temporarios = [
        "503",
        "UNAVAILABLE",
        "429",
        "RESOURCE_EXHAUSTED",
        "500",
        "INTERNAL",
        "502",
        "504",
        "DEADLINE_EXCEEDED"
    ]

    return any(
        codigo in mensagem
        for codigo in codigos_temporarios
    )


def executar_com_retentativas(funcao, descricao):
    """
    Executa uma operação até quatro vezes.

    Se ocorrer um erro temporário:
    - aguarda dois segundos;
    - tenta novamente;
    - se esgotar as tentativas, informa que o serviço
      está indisponível.
    """

    for tentativa in range(1, MAX_TENTATIVAS + 1):

        try:
            print(f"\n{descricao}...")

            return funcao()

        except Exception as erro:

            if not erro_temporario(erro):
                raise

            if tentativa == MAX_TENTATIVAS:

                print(
                    "\nServiço não disponível no momento. "
                    "Tente novamente mais tarde."
                )

                raise RuntimeError(
                    "O Gemini permaneceu indisponível após "
                    "quatro tentativas."
                ) from erro

            print(
                f"\nGemini temporariamente indisponível. "
                f"Tentativa {tentativa}/{MAX_TENTATIVAS}."
            )

            print(
                f"Aguardando {TEMPO_ESPERA} segundos "
                "para tentar novamente..."
            )

            time.sleep(TEMPO_ESPERA)


# ============================================================
# 3. SAÍDA E EXTRAÇÃO DE TEXTO
# ============================================================

def extrair_texto(conteudo):
    """
    Extrai somente o texto retornado pelo Gemini.
    """

    if isinstance(conteudo, str):
        return conteudo

    if isinstance(conteudo, list):

        textos = []

        for bloco in conteudo:

            if isinstance(bloco, dict):
                if bloco.get("type") == "text":
                    textos.append(bloco.get("text", ""))

        return "\n".join(textos)

    return str(conteudo)


# ============================================================
# 4. SAÍDA ESTRUTURADA COM PYDANTIC
# ============================================================

class RelatorioInvestigacao(BaseModel):
    """
    Define o formato obrigatório do relatório.
    """

    resumo: str = Field(
        description="Resumo do andamento da investigação."
    )

    suspeitos: list[str] = Field(
        description="Lista dos suspeitos identificados."
    )

    pistas_confirmadas: list[str] = Field(
        description="Pistas e informações confirmadas."
    )

    contradicoes: list[str] = Field(
        description="Possíveis contradições encontradas."
    )

    hipotese_atual: str = Field(
        description="Hipótese atual do investigador, sem revelar "
                    "a solução secreta."
    )

    proximos_passos: list[str] = Field(
        description="Sugestões para continuar a investigação."
    )


# Criamos uma versão do modelo especializada em gerar
# relatórios que respeitem a estrutura definida acima.

modelo_relatorio = modelo.with_structured_output(
    RelatorioInvestigacao,
    method="json_schema",
    include_raw=True
)


# ============================================================
# 5. INSTRUÇÕES DO INVESTIGADOR
# ============================================================

instrucao = SystemMessage(
    content="""
Você é o narrador de um jogo interativo de investigação.

Sua função é conduzir o jogador por um mistério fictício.

REGRAS:

1. Mantenha consistência com os fatos, personagens,
   pistas e acontecimentos estabelecidos.

2. Não altere os álibis ou as características dos personagens
   sem uma justificativa dentro da história.

3. O jogador pode entrevistar suspeitos, solicitar pistas,
   analisar depoimentos e apresentar hipóteses.

4. Responda naturalmente às perguntas do jogador.

5. Não revele o culpado nem a solução antes que o jogador
   solicite explicitamente o encerramento do caso.

6. Lembre-se das informações mencionadas anteriormente.

7. Se uma informação ainda não foi descoberta, não a invente
   como se já tivesse sido confirmada.

8. Permita que o jogador faça perguntas livremente.

9. Responda sempre em português.

10. Mantenha uma narrativa interessante e interativa.

11. O jogador pode escolher como deseja ser chamado.
   Respeite essa preferência durante toda a investigação.
"""
)


# ============================================================
# 6. CRIAÇÃO DO CASO
# ============================================================

print("\n==========================================")
print("          JOGO DE INVESTIGAÇÃO")
print("==========================================")

print("\nPreparando um novo caso...")

prompt_caso = HumanMessage(
    content="""
Crie uma investigação fictícia de mistério.

O caso deve envolver o desaparecimento de um objeto valioso
durante um evento em uma mansão.

Crie:

- Uma introdução envolvente.
- Quatro suspeitos.
- Personalidade e motivação de cada suspeito.
- Álibis individuais.
- Cinco pistas relevantes.
- Uma solução única e lógica.

Defina previamente a solução e mantenha os fatos consistentes.

Não revele o culpado durante a apresentação inicial.

Utilize as marcações abaixo:

[CASO_PUBLICO]
Apresente o título, a introdução, os personagens e
as informações iniciais disponíveis ao jogador.
[/CASO_PUBLICO]

[SOLUCAO_SECRETA]
Apresente o culpado, o que realmente aconteceu e a
explicação lógica de todas as pistas.
[/SOLUCAO_SECRETA]

A solução secreta deve permanecer no contexto interno
da investigação e não pode aparecer na apresentação pública.
"""
)


def criar_caso():
    return modelo.invoke(
        [instrucao, prompt_caso]
    )


try:

    resposta_caso = executar_com_retentativas(
        criar_caso,
        "Gerando o caso"
    )

except Exception:
    raise SystemExit


texto_caso = extrair_texto(resposta_caso.content)

caso_publico = re.search(
    r"\[CASO_PUBLICO\](.*?)\[/CASO_PUBLICO\]",
    texto_caso,
    re.DOTALL
)

solucao_secreta = re.search(
    r"\[SOLUCAO_SECRETA\](.*?)\[/SOLUCAO_SECRETA\]",
    texto_caso,
    re.DOTALL
)

if not caso_publico or not solucao_secreta:

    print("\nNão foi possível organizar o caso gerado.")
    print("Execute novamente o programa.")
    raise SystemExit


# ============================================================
# 7. HISTÓRICO DA CONVERSA
# ============================================================

# Guardamos as mensagens localmente para que o LangChain
# consiga identificar a interação anterior do Gemini.
#
# Com use_previous_interaction_id=True, a integração utiliza
# o ID da interação armazenada no servidor e envia somente
# as mensagens necessárias para continuar a conversa.

historico = [
    prompt_caso,
    resposta_caso
]


# ============================================================
# 8. APRESENTAÇÃO DO CASO
# ============================================================

print("\n==========================================")
print("                NOVO CASO")
print("==========================================")

print(caso_publico.group(1).strip())

print("\n==========================================")
print("          INVESTIGAÇÃO INICIADA")
print("==========================================")

print("\nComandos disponíveis:")
print("/relatorio - gerar relatório estruturado")
print("/solucao   - revelar o desfecho")
print("/sair      - encerrar a investigação")


# ============================================================
# 9. STREAMING DE RESPOSTAS
# ============================================================


def responder_com_streaming(mensagens):
    """
    Recebe os fragmentos reais do Gemini e os apresenta
    em pequenos blocos para melhorar a leitura no terminal.

    Não espera a resposta completa para começar a exibir.
    """

    import sys

    TAMANHO_BLOCO = 25

    for tentativa in range(1, MAX_TENTATIVAS + 1):

        texto_recebido = False
        resposta_completa = None
        buffer = ""

        try:

            print("\n\nInvestigador: ", end="", flush=True)

            # O modelo começa a transmitir a resposta.
            for parte in modelo.stream(mensagens):

                # Guarda os fragmentos para reconstruir
                # a mensagem completa ao final.
                if resposta_completa is None:
                    resposta_completa = parte
                else:
                    resposta_completa = resposta_completa + parte

                # Recupera o texto do fragmento atual.
                texto = parte.text

                if not texto:
                    continue

                texto_recebido = True

                # Acumula os fragmentos.
                buffer += texto

                # Exibe quando atingir um tamanho suficiente
                # ou quando terminar uma frase/palavra.
                if (
                    len(buffer) >= TAMANHO_BLOCO
                    or buffer.endswith((" ", "\n", ".", "!", "?", ","))
                ):

                    sys.stdout.write(buffer)
                    sys.stdout.flush()

                    buffer = ""

            # Exibe qualquer texto que tenha sobrado no buffer.
            if buffer:
                sys.stdout.write(buffer)
                sys.stdout.flush()

            print()

            if resposta_completa is None:
                raise RuntimeError(
                    "O Gemini não retornou conteúdo."
                )

            return resposta_completa

        except Exception as erro:

            # Se a resposta já começou, não repetimos
            # a requisição para evitar duplicar o texto.
            if texto_recebido:
                raise

            if not erro_temporario(erro):
                raise

            if tentativa == MAX_TENTATIVAS:

                print(
                    "\nServiço não disponível no momento. "
                    "Tente novamente mais tarde."
                )

                raise RuntimeError(
                    "Não foi possível completar o streaming."
                ) from erro

            print(
                f"\nServiço temporariamente indisponível. "
                f"Tentativa {tentativa}/{MAX_TENTATIVAS}."
            )

            print(
                f"Aguardando {TEMPO_ESPERA} segundos..."
            )

            time.sleep(TEMPO_ESPERA)


# ============================================================
# 10. GERAÇÃO DO RELATÓRIO ESTRUTURADO
# ============================================================

def gerar_relatorio():
    """
    Solicita ao Gemini um relatório seguindo o modelo Pydantic.
    """

    mensagens = historico + [
        HumanMessage(
            content="""
Gere um relatório estruturado da investigação até agora.

Considere somente as informações e pistas disponíveis
na conversa.

Não revele a solução secreta nem invente pistas confirmadas.
"""
        )
    ]

    return modelo_relatorio.invoke(mensagens)


def exibir_relatorio(relatorio):

    print("\n==========================================")
    print("          RELATÓRIO DA INVESTIGAÇÃO")
    print("==========================================")

    print("\nRESUMO:")
    print(relatorio.resumo)

    print("\nSUSPEITOS:")

    for suspeito in relatorio.suspeitos:
        print(f"- {suspeito}")

    print("\nPISTAS CONFIRMADAS:")

    for pista in relatorio.pistas_confirmadas:
        print(f"- {pista}")

    print("\nCONTRADIÇÕES:")

    for contradicao in relatorio.contradicoes:
        print(f"- {contradicao}")

    print("\nHIPÓTESE ATUAL:")
    print(relatorio.hipotese_atual)

    print("\nPRÓXIMOS PASSOS:")

    for passo in relatorio.proximos_passos:
        print(f"- {passo}")

    print("\n==========================================")


# ============================================================
# 11. INTERAÇÃO COM O JOGADOR
# ============================================================

while True:

    pergunta = input("\nVocê: ").strip()

    if not pergunta:
        continue

    if pergunta.lower() in ["/sair", "sair"]:

        print("\nInvestigação encerrada.")
        break

    # -----------------------------------------
    # SAÍDA ESTRUTURADA
    # -----------------------------------------

    if pergunta.lower() == "/relatorio":

        try:

            resultado = executar_com_retentativas(
                gerar_relatorio,
                "Organizando o relatório"
            )

            # include_raw=True permite acessar a mensagem
            # original do Gemini e manter a continuidade
            # da memória no servidor.

            resposta_original = resultado["raw"]
            relatorio = resultado["parsed"]

            if resultado["parsing_error"] is not None:
                raise resultado["parsing_error"]

            if relatorio is None:
                raise ValueError(
                    "O Gemini não retornou um relatório válido."
                )

            historico.append(
                HumanMessage(
                    content="Gere um relatório da investigação."
                )
            )

            historico.append(resposta_original)

            exibir_relatorio(relatorio)

        except Exception as erro:

            print("\nNão foi possível gerar o relatório.")
            print(type(erro).__name__, erro)

        continue

    # -----------------------------------------
    # REVELAÇÃO DA SOLUÇÃO
    # -----------------------------------------

    if pergunta.lower() == "/solucao":

        pergunta_final = HumanMessage(
            content="""
Revele agora a solução completa da investigação.

Apresente o culpado, explique o que aconteceu e demonstre
como as pistas e os depoimentos levam à conclusão.
"""
        )

        historico.append(pergunta_final)

        try:

            resposta = executar_com_retentativas(
                lambda: modelo.invoke(historico),
                "Preparando a solução"
            )

            historico.append(resposta)

            print("\n=== SOLUÇÃO DO CASO ===")
            print(extrair_texto(resposta.content))

        except Exception as erro:

            print("\nNão foi possível revelar a solução.")
            print(type(erro).__name__, erro)

        break

    # -----------------------------------------
    # CONVERSA NORMAL COM STREAMING
    # -----------------------------------------

    mensagem_usuario = HumanMessage(
        content=pergunta
    )

    historico.append(mensagem_usuario)

    try:

        resposta = responder_com_streaming(historico)

        # Armazena a resposta completa, inclusive os metadados
        # que permitem continuar a interação no servidor.

        historico.append(
            AIMessage(
                content=resposta.content,
                additional_kwargs=resposta.additional_kwargs,
                response_metadata=resposta.response_metadata
            )
        )

    except Exception as erro:

        # Retiramos a mensagem que não recebeu resposta,
        # para não deixá-la como uma interação incompleta.

        historico.pop()

        print("\nNão foi possível concluir a resposta.")
        print(type(erro).__name__, erro)
