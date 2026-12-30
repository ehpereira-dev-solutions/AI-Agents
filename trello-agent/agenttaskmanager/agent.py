from google.adk.agents.llm_agent import Agent
from trello import TrelloClient
from dotenv import load_dotenv
from datetime import datetime
import os

load_dotenv() # Lê o arquivo .env e carrega as variáveis na memória

# Busca cada chave pelo nome exato definido no .env

API_KEY = os.getenv('TRELLO_API_KEY')
API_SECRET = os.getenv('TRELLO_API_SECRET')
TOKEN = os.getenv('TRELLO_TOKEN')

# Identificando: dia, mês, ano e hora, minuto e segundo com datetime.now()
def get_temporal_context():
    now = datetime.now()
    return now.strftime('%d/%m/%Y %H:%M:%S')

def _get_dio_board():
    client = TrelloClient(
        api_key=API_KEY,
        api_secret=API_SECRET,
        token=TOKEN
    )
    boards = client.list_boards()
    return next((b for b in boards if b.name == 'DIO'), None)


# Adicionando tarefas com o agente de IA

def adicionar_tarefa(nome_da_task: str, descricao_da_task: str, due_date: str = ""):
    try:
        meu_board = _get_dio_board()
        if not meu_board:
            return "❌ Quadro DIO não encontrado no Trello."

        listas = meu_board.list_lists()
        minha_lista = next(
            (l for l in listas if l.name.upper() in ['A FAZER', 'TO DO', 'TODO']),
            None
        )
        if not minha_lista:
            return "❌ Coluna 'A FAZER' não encontrada no quadro DIO."

        print("Quadro encontrado com sucesso")

        minha_lista.add_card(
            name=nome_da_task,
            desc=descricao_da_task,
            due=due_date or None
        )
        return f"✅ Card '{nome_da_task}' criado com sucesso na coluna '{minha_lista.name}'."

    except Exception as e:
        return f"❌ Erro inesperado ao conectar com o Trello: {str(e)}"


def remover_tarefa(identificador: str) -> str:
    try:
        meu_board = _get_dio_board()
        if not meu_board:
            return "❌ Quadro DIO não encontrado no Trello."

        alvo = identificador.strip().lower()
        for lista in meu_board.list_lists():
            for card in lista.list_cards():
                # Aceita tanto o id exato quanto o nome do card (não diferencia maiúsculas e minúsculas)
                if card.id.lower() == alvo or card.name.strip().lower() == alvo:
                    nome_removido = card.name
                    card.delete()
                    return f"🗑 Card '{nome_removido}' removido da lista '{lista.name}'."

        return f"❌ Tarefa '{identificador}' não encontrada no quadro DIO."

    except Exception as e:
        return f"❌ Erro ao remover tarefa no Trello: {str(e)}"


# Listar todas as tarefas ou filtrar por coluna

def listar_tarefas(status: str = 'todas'):
    try:
        meu_board = _get_dio_board()
        if not meu_board:
            return "❌ Quadro DIO não encontrado no Trello."

        listas = meu_board.list_lists()
        status_lower = status.strip().lower()

        if status_lower == 'todas':
            listas_filtradas = listas
        elif status_lower == 'a fazer':
            listas_filtradas = [l for l in listas if l.name.upper() in ['A FAZER', 'TO DO', 'TODO']]
        elif status_lower == 'em andamento':
            listas_filtradas = [l for l in listas if l.name.upper() in ['EM ANDAMENTO', 'EM EXECUÇÃO', 'DOING']]
        elif status_lower in ['concluído', 'concluido']:
            listas_filtradas = [l for l in listas if l.name.upper() in ['CONCLUÍDO', 'CONCLUIDO', 'DONE']]
        else:
            listas_filtradas = listas

        tarefas = []
        for lista in listas_filtradas:
            for card in lista.list_cards():
                tarefas.append({
                    "nome": card.name,
                    "descricao": card.desc,
                    "vencimento": card.due,
                    "status": lista.name,
                    "id": card.id
                })
        return tarefas

    except Exception as e:
        return f"❌ Erro ao listar tarefas no Trello: {str(e)}"


def mudar_status_tarefa(nome_da_task: str, no_status: str) -> str:
    try:
        meu_board = _get_dio_board()
        if not meu_board:
            return "❌ Quadro DIO não encontrado no Trello."

        status_map = {
            'a fazer': ['A FAZER', 'TO DO', 'TODO'],
            'em andamento': ['EM ANDAMENTO', 'EM EXECUÇÃO', 'DOING'],
            'concluido': ['CONCLUÍDO', 'CONCLUIDO', 'DONE'],
            'concluído': ['CONCLUÍDO', 'CONCLUIDO', 'DONE']
        }

        nomes_destino = status_map.get(no_status.strip().lower())
        if not nomes_destino:
            return "❌ Status inválido. Use: 'a fazer', 'em andamento' ou 'concluído'."

        listas = meu_board.list_lists()
        lista_destino = next((l for l in listas if l.name.upper() in nomes_destino), None)
        if not lista_destino:
            return f"❌ Coluna de destino para '{no_status}' não encontrada no quadro DIO."

        alvo = nome_da_task.strip().lower()
        card_encontrado = None
        lista_origem = None

        for lista in listas:
            for card in lista.list_cards():
                if card.id.lower() == alvo or card.name.strip().lower() == alvo:
                    card_encontrado = card
                    lista_origem = lista
                    break
            if card_encontrado:
                break

        if not card_encontrado:
            return f"❌ Card '{nome_da_task}' não encontrado no quadro DIO."

        card_encontrado.change_list(lista_destino.id)
        return f"✅ {card_encontrado.name}: {lista_origem.name} -> {lista_destino.name}"

    except Exception as e:
        return f"❌ Erro: {str(e)}"


root_agent = Agent(
    model='gemini-helium',
    name='root_agent',
    description='Agente de organização de tarefas do Trello no quadro DIO',
    instruction="""
        Você é um agente de organização de tarefas.
        Sempre inicie perguntando quais as tarefas do dia informando a data do dia capturada pela
        tool get_temporal_context, e depois vá perguntando se tem mais alguma tarefa.
        Suas funções:

        1. Adicionar novas tarefas com nome e descrição →→→→→→
        2. Listar todas as tarefas ou filtrar por status
        3. Marcar tarefas como concluídas
        4. Remover tarefas da lista ←←←←←
        5. Mudar status da tarefa ↓↑
        6. Gerar contexto temporal (data e hora atual)
    """,
    tools=[get_temporal_context, adicionar_tarefa, remover_tarefa, listar_tarefas, mudar_status_tarefa],
)
        
            
                            