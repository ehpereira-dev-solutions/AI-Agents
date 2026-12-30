# Trello Agent — Agente de IA para Gestão de Tarefas

Projeto desenvolvido durante o **Bootcamp DIO — IA do zero ao primeiro agente**, consistindo em um agente inteligente construído com **Google ADK (Agent Development Kit)** integrado à API do **Trello** para gerenciar tarefas em linguagem natural no quadro `DIO`.

---

## 🛠️ Ferramentas, Linguagem e Plataformas

- **Linguagem:** Python 3.13
- **Framework de Agentes:** [Google ADK (`google-adk`)](https://google.github.io/adk-docs/)
- **Bibliotecas:**
  - `google-adk` — criação, orquestração e interface web (`adk web`) do agente
  - `py-trello` — integração com a API do Trello
  - `python-dotenv` — carregamento seguro de variáveis de ambiente via `.env`
- **Modelo de IA:** `gemini-helium` (via Google AI Studio API Key)
- **Plataformas / Sites:**
  - **Google AI Studio** — geração da API Key e acesso aos modelos Gemini
  - **Trello** — quadro `DIO` onde as tarefas são criadas, listadas, movidas e removidas
- **Ambiente de Desenvolvimento:** Visual Studio Code (Windows / PowerShell) com ambiente virtual `.venv`

---

## ⚙️ Funcionalidades do Agente

O agente `agenttaskmanager` expõe 5 *tools* para o LLM:

1. **`get_temporal_context`** — captura data e hora atuais do sistema.
2. **`adicionar_tarefa`** — cria um novo card na coluna `A FAZER` (ou `TO DO` / `TODO`) do quadro `DIO`, com nome, descrição e vencimento opcional.
3. **`listar_tarefas`** — lista todas as tarefas ou filtra por status (`todas`, `a fazer`, `em andamento`, `concluído`).
4. **`mudar_status_tarefa`** — move um card entre colunas (`A FAZER`, `EM ANDAMENTO` / `EM EXECUÇÃO` / `DOING`, `CONCLUÍDO` / `CONCLUIDO` / `DONE`).
5. **`remover_tarefa`** — remove um card pelo ID exato ou pelo nome (sem diferenciar maiúsculas e minúsculas).

---

## 🌳 Árvore do Projeto

```text
trello-agent/
├── agenttaskmanager/
│   ├── __init__.py       # Expõe o módulo agent para o Google ADK
│   ├── agent.py          # Definição do agente e das tools de integração com o Trello
│   ├── .env              # Credenciais reais (NÃO versionado — ignorado pelo .gitignore)
│   ├── .env.exemplo      # Modelo de variáveis de ambiente para configuração
│   ├── .adk/             # Dados locais/sessões do ADK (ignorado pelo .gitignore)
│   └── __pycache__/      # Cache do Python (ignorado pelo .gitignore)
├── .venv/                # Ambiente virtual Python (ignorado pelo .gitignore)
├── .gitignore            # Protege chaves secretas, .venv e arquivos temporários
├── requirements.txt      # Dependências do projeto
└── README.md             # Documentação do projeto
```

---

## ▶️ Como Executar

1. **Na raiz do projeto (`trello-agent`), crie e ative o ambiente virtual:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. **Instale as dependências:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure as credenciais:**
   Copie `agenttaskmanager/.env.exemplo` para `agenttaskmanager/.env` e preencha:
   - `GOOGLE_API_KEY` (Google AI Studio)
   - `TRELLO_API_KEY`, `TRELLO_API_SECRET` e `TRELLO_TOKEN` (Trello)

4. **Inicie o agente (sempre a partir da pasta `trello-agent`):**
   ```powershell
   adk web
   ```
   Depois acesse `http://127.0.0.1:8000` e selecione `agenttaskmanager`.

   *(Alternativa pelo terminal: `adk run agenttaskmanager`)*

---

## 📊 Análise do Desafio e Resultados

- **Nível do desafio:** **Intermediário para avançado** — embora o código final seja enxuto, ele exige combinar conceitos de engenharia de software e IA aplicada: estruturação de projeto para descoberta de pacotes pelo ADK, configuração de ambiente virtual, autenticação em duas APIs externas (Google e Trello), tratamento de exceções, depuração de erros de sintaxe/indentação e interpretação de erros HTTP reais (como `503 UNAVAILABLE` em picos de demanda do servidor).
- **Resultados obtidos:**
  - O agente executou corretamente o fluxo completo no `ADK Dev UI`, acionando múltiplas *tools* em cadeia (`get_temporal_context` e `listar_tarefas`) e respondendo em linguagem natural.
  - Teste real concluído com sucesso no Trello: criação automática do card **"Entregar projeto do Desafio Final do bootcamp"** na coluna **`A FAZER`** do quadro **`DIO`**, além da leitura dos demais cards existentes no quadro.
- **Aprendizado principal:** construir um agente confiável vai além do *prompt* — envolve dar feedback claro de sucesso/erro em cada *tool*, validar entradas e estados externos (quadro/coluna/card inexistentes), entender o diretório correto de execução e saber diferenciar falhas locais de instabilidades externas da API.

---

> [!CAUTION]
> ## ⚠️ Aviso de Segurança: O que NUNCA subir para o GitHub
>
> Antes de executar `git add`, `git commit` ou publicar qualquer repositório, verifique seu `.gitignore` e os arquivos *staged*. **Nunca** envie:
>
> - **Arquivos `.env`** ou qualquer arquivo contendo `API_KEY`, `API_SECRET`, `TOKEN`, senhas, strings de conexão de banco de dados ou chaves privadas (`.pem`, `.key`, JSON de *service account*).
> - **Credenciais *hardcoded*** dentro do código-fonte (mesmo em repositórios de estudo ou privados).
> - **Ambiente virtual (`.venv/` / `venv/`)** — deixa o repositório pesado e quebra a portabilidade; suba apenas o `requirements.txt`.
> - **Caches e arquivos temporários** (`__pycache__/`, `*.pyc`, `.adk/`, logs locais e bancos de teste com dados reais).
>
> **Por que isso é crítico?** Em segundos após um *push* público, robôs varrem o GitHub em busca de chaves expostas. Isso pode gerar uso indevido da sua conta, cobranças inesperadas em nuvem, acesso não autorizado a quadros/repositórios e incidentes graves de segurança em projetos pessoais e corporativos. Se uma chave vazar por acidente, **revogue e gere outra imediatamente** — apenas apagar o arquivo em um novo commit não remove o segredo do histórico do Git.
