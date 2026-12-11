# Inteligência de Mercado com um Time de Agentes de IA — do terminal à web app

🧩 **Estudo de Caso 1** do curso **Construção e Deploy de Agentes de IA**: uma aplicação de inteligência de mercado em que um **time de agentes de IA** pesquisa e resume informações sobre empresas e ativos financeiros. Em ordem:

- **O time** — dois agentes especializados, montados com **phidata** e o LLM `openai/gpt-oss-120b` do **Groq**: um **Analista Financeiro** (cotações, fundamentos e recomendações, via Yahoo Finance) e um **Pesquisador Web** (notícias recentes, via DuckDuckGo)
- **A coordenação** — um **Agente Líder** que divide a tarefa entre os dois e junta tudo numa resposta só, com as fontes
- **A evolução** — o projeto cresce em **três versões**: resultado no **terminal** (v1), relatório gravado em **arquivo de texto** (v2) e uma **web app em Streamlit** (v3), com pergunta livre, download do relatório e gráficos de cotação e volume

> ### ⭐ O resultado
> Na web app (v3), o usuário escreve a pergunta, clica em **Executar Análise** e recebe um relatório com o resumo das recomendações dos analistas, as notícias mais recentes com as fontes e os próximos passos — tudo pronto para baixar. Ao lado, o painel de mercado mostra a cotação e o volume negociado do ativo e do período escolhidos. → [v3 — Web app com Streamlit](#v3--web-app-com-streamlit)

O exemplo de partida é a **Apple (AAPL)**. Este README explica **o que cada versão faz e o que ela acrescenta à anterior**, para um leigo acompanhar o aprofundamento do projeto.

---

## Visão geral

![Arquitetura do time de agentes de inteligência de mercado](arquitetura-linkedin.svg)

**Como ler o desenho, em linguagem simples** (os números seguem os fluxos do diagrama):

1. O **usuário** pede a análise. Na v1 e na v2 a pergunta está fixa no código (Apple); na v3 ela é escrita na tela.
2. O **Agente Líder** delega: o **Analista Financeiro** consulta o **Yahoo Finance** e o **Pesquisador Web** busca notícias no **DuckDuckGo**.
3. Os três agentes "pensam" com o mesmo LLM, o `openai/gpt-oss-120b`, hospedado no **Groq**. A chave de acesso fica no arquivo `.env`, fora do código.
4. O **relatório consolidado** chega ao usuário de um jeito diferente em cada versão: no terminal (v1), em `resultados.txt` (v2) ou na web app (v3).
5. Na v3, os **gráficos** de cotação e volume vêm direto do `yfinance`, sem passar pelos agentes — eles funcionam mesmo antes de qualquer análise.

> A imagem também está em [`arquitetura-linkedin.png`](arquitetura-linkedin.png), em alta resolução.

---

## A evolução do código, em três versões

As três versões usam **o mesmo time de agentes**. O que muda, a cada passo, é **como a pergunta chega** e **como o resultado chega a quem pergunta** — do protótipo no terminal até uma aplicação que qualquer pessoa usa pelo navegador.

| Versão | Arquivo | Pergunta | Onde sai o resultado | O que acrescenta |
|---|---|---|---|---|
| **v1** | [`dsa_ec1_v1.py`](dsa_ec1_v1.py) | fixa no código (Apple) | terminal | O time de agentes funcionando |
| **v2** | [`dsa_ec1_v2.py`](dsa_ec1_v2.py) | fixa no código (Apple) | arquivo [`resultados.txt`](resultados.txt) | Captura a resposta e guarda o relatório |
| **v3** | [`dsa_ec1_v3.py`](dsa_ec1_v3.py) | escrita pelo usuário | página web (Streamlit) + download | Interface, pergunta livre e gráficos de mercado |

---

### v1 — O time de agentes no terminal

**O que faz.** Monta os três agentes e pede ao time: *"Resumir as recomendações dos analistas sobre investimentos e compartilhar as informações mais recentes sobre a Apple."* A resposta aparece no terminal, junto com o passo a passo de quais ferramentas cada agente chamou.

**Conceito.**
- **Agente de IA** é um programa que usa um LLM para decidir o que fazer e chama **ferramentas** para buscar dados. *Analogia:* um estagiário que sabe a quem perguntar e onde procurar.
- **Time de agentes** é um grupo de agentes com papéis diferentes e um **líder** que distribui o trabalho. *Analogia:* um editor que pede os números ao analista, as notícias ao repórter e escreve a matéria final.

**Como o código faz.**
- O arquivo `.env` é carregado (é ali que está a `GROQ_API_KEY`), e a função `dsa_verificar_conexao()` testa a internet — sem conexão, os agentes são criados **sem ferramentas**, para não quebrar.
- **Analista Financeiro:** `YFinanceTools(stock_price=True, analyst_recommendations=True, stock_fundamentals=True)`, com a instrução de criar tabelas.
- **Pesquisador Web:** `DuckDuckGo()`, com a instrução de sempre citar as fontes.
- **Agente Líder:** `Agent(team=[...])`, que recebe os dois como equipe. Todos usam `Groq(id="openai/gpt-oss-120b")` e respondem em português.
- `print_response(...)` executa a tarefa e imprime o resultado; `debug_mode=True` mostra cada chamada de ferramenta.

**Por que assim.** É o protótipo: prova que o time funciona antes de investir em qualquer interface. A limitação é clara — o resultado só existe na tela do terminal e se perde ao fechá-lo.

---

### v2 — O relatório gravado em arquivo

**O que acrescenta.** O mesmo time, a mesma pergunta, mas agora a resposta é **capturada** e salva em [`resultados.txt`](resultados.txt), com o cabeçalho `=== RELATÓRIO DE INTELIGÊNCIA DE MERCADO ===`.

**Conceito.** A resposta do time não é só texto: é um "pacote" (`RunResponse`) com vários campos — o conteúdo, o modelo usado, as ferramentas chamadas e outros detalhes. A v2 abre esse pacote e pega apenas o campo de conteúdo. *Analogia:* de uma encomenda, guardar o produto e descartar a caixa e a nota.

**Como o código faz.**
- Troca `print_response(...)` por `run(...)` e percorre os campos da resposta, guardando só o que vem no campo `"content"`.
- Antes de gravar, confere se a resposta não veio vazia; se veio, avisa no terminal em vez de criar um arquivo em branco.
- Grava com `encoding="utf-8"`, para os acentos saírem certos.

**Por que assim.** Um relatório que fica num arquivo pode ser lido depois, compartilhado e comparado com análises futuras. É o primeiro passo de "ferramenta de teste" para "algo que gera um entregável".

📄 **Exemplo de saída:** [`resultados.txt`](resultados.txt) — a tabela de recomendações dos analistas para AAPL, a interpretação do consenso e as notícias recentes com as fontes.

---

### v3 — Web app com Streamlit

**O que acrescenta.** Uma **página web** que roda no navegador (`streamlit run dsa_ec1_v3.py`). O usuário:
- **escreve a própria pergunta** (com sugestões prontas, como comparar Apple e Microsoft ou resumir as recomendações sobre a Petrobras);
- clica em **Executar Análise** e lê o relatório na própria página;
- **baixa o relatório** em `resultados.txt`, no mesmo formato da v2;
- acompanha, ao lado, o **painel de mercado**: escolhe o ativo (ex.: `AAPL`, `MSFT`, `PETR4.SA`) e o período (1 mês a 1 ano) e vê o último fechamento, a variação no período, o maior fechamento, a **evolução da cotação** e o **volume negociado**.

📸 **A web app em funcionamento** — painel de mercado da AAPL em 3 meses e o relatório gerado pelo time de agentes, com recomendações, notícias com fontes, próximos passos e o botão de download:

![Web app de inteligência de mercado em Streamlit](imagens/app_web.png)

**Conceito.**
- **Streamlit** transforma um script Python numa página web, sem escrever HTML nem JavaScript.
- **Estado da sessão** (`st.session_state`) é a "memória" da página: guarda o último relatório para ele não sumir quando o usuário muda os filtros dos gráficos.
- **Cache** (`@st.cache_data`, 15 minutos) evita buscar as mesmas cotações de novo a cada clique. *Analogia:* anotar a resposta num post-it em vez de ligar outra vez para perguntar.

**Como o código faz.**
- O time de agentes passa a ser criado dentro da função `dsa_cria_time_agentes()`, a mesma definição da v1 e da v2, chamada só quando o usuário clica em **Executar Análise**.
- A resposta é extraída com `response.get_content_as_string()` e mostrada em Markdown, com tabelas e links.
- Os gráficos usam `yfinance` + **Altair** e são **independentes dos agentes**: os filtros da barra lateral controlam os gráficos; a análise com IA segue o texto escrito pelo usuário.
- Erros são tratados na tela: pergunta vazia, falta de internet, ativo sem dados ou falha do time de agentes viram avisos, não uma página quebrada.
- A barra lateral apresenta o time (Analista Financeiro, Pesquisador Web, Agente Líder) e lembra que **IA generativa comete erros — sempre valide as respostas e as fontes**.

**Por que assim.** É o percurso completo do estudo de caso: da configuração dos agentes à **aplicação interativa**, juntando pesquisa assistida por IA e visualização de dados para apoiar a análise de mercado.

---

## Como rodar

```bash
conda create --name aiagentenv python=3.12
conda activate aiagentenv
pip install -r requirements.txt

python dsa_ec1_v1.py            # v1: resultado no terminal
python dsa_ec1_v2.py            # v2: grava resultados.txt
streamlit run dsa_ec1_v3.py     # v3: abre a web app no navegador (localhost:8501)
```

> **A chave do Groq não está no repositório.** Crie um arquivo `.env` na pasta do projeto com `GROQ_API_KEY=<SUA_CHAVE>`.

---

## Ajustes de compatibilidade

| Ponto | O que acontece | Como foi resolvido |
|---|---|---|
| **Modelo do Groq** | O Groq aposenta modelos de tempos em tempos | Os três agentes usam `openai/gpt-oss-120b` |
| **Busca no DuckDuckGo** | O phidata importa o pacote antigo `duckduckgo_search`, que foi substituído pelo `ddgs` | O arquivo local [`duckduckgo_search.py`](duckduckgo_search.py) "traduz" as chamadas antigas para o `ddgs` e devolve lista vazia quando não há resultados |
| **Yahoo Finance** | Versões antigas do `yfinance` são bloqueadas pelo Yahoo | `yfinance 1.7.0` no [`requirements.txt`](requirements.txt) |
| **phidata × Agno** | O phidata (`from phi...`) é o nome antigo do framework **Agno** (`from agno...`) | O projeto segue no phidata, como na aula; veja [Sobre o framework: phidata → Agno](#sobre-o-framework-phidata--agno) |

### Sobre o framework: phidata → Agno

O projeto passou por uma mudança de nome:
- **Phidata (Phi):** nome anterior do framework.
- **Agno:** nome atual do framework.

Por isso, você encontra exemplos de código utilizando `from phi...` em tutoriais mais antigos e `from agno...` na documentação atual. Este projeto usa o phidata, como na aula. No Agno, os imports ficam assim:

| phidata (este projeto) | Agno (atual) |
|---|---|
| `from phi.agent import Agent` | `from agno.agent import Agent` |
| `from phi.model.groq import Groq` | `from agno.models.groq import Groq` |
| `from phi.tools.duckduckgo import DuckDuckGo` | `from agno.tools.duckduckgo import DuckDuckGoTools` |
| `from phi.tools.yfinance import YFinanceTools` | `from agno.tools.yfinance import YFinanceTools` |

Observe que alguns nomes de classes também mudaram, como `DuckDuckGo` para `DuckDuckGoTools`.

---

## Arquivos do projeto

| Arquivo | Conteúdo |
|---|---|
| [`dsa_ec1_v1.py`](dsa_ec1_v1.py) | v1 — time de agentes com resultado no terminal |
| [`dsa_ec1_v2.py`](dsa_ec1_v2.py) | v2 — grava o relatório em `resultados.txt` |
| [`dsa_ec1_v3.py`](dsa_ec1_v3.py) | v3 — web app em Streamlit, com relatório, download e gráficos |
| [`duckduckgo_search.py`](duckduckgo_search.py) | Camada de compatibilidade entre o phidata e o `ddgs` |
| [`resultados.txt`](resultados.txt) | Exemplo de relatório gerado (Apple) |
| [`requirements.txt`](requirements.txt) | Bibliotecas com versão fixa |
| [`LEIAME.txt`](LEIAME.txt) | Roteiro original de execução e a nota phidata → Agno |
| [`arquitetura-linkedin.svg`](arquitetura-linkedin.svg) · [`.png`](arquitetura-linkedin.png) | O desenho da arquitetura |
| [`imagens/`](imagens) | Print da web app em funcionamento |

---

## Glossário

| Termo | Em uma linha |
|---|---|
| **Agente de IA** | Programa que usa um LLM para decidir e agir, chamando ferramentas (busca, dados financeiros). |
| **Agente Líder** | O agente que coordena o time: divide a tarefa e junta as respostas. |
| **Altair** | Biblioteca de gráficos usada na v3. |
| **Chave de API** | Senha que um programa usa para acessar um serviço (aqui, o Groq). |
| **`.env`** | Arquivo com segredos (a chave do Groq), fora do código. |
| **DuckDuckGo / ddgs** | Buscador usado pelo Pesquisador Web; `ddgs` é a biblioteca Python que o consulta. |
| **Fundamentos** | Indicadores da empresa, como lucro, receita e valor de mercado. |
| **Groq** | Serviço que hospeda LLMs e responde muito rápido. |
| **LLM** | Modelo de linguagem: o "cérebro" que escreve as respostas dos agentes. |
| **phidata (Agno)** | Biblioteca Python usada para montar os agentes e o time; Agno é o nome atual do phidata. |
| **Recomendações de analistas** | Contagem de "compra", "manter" e "venda" dadas por analistas de mercado para uma ação. |
| **Streamlit** | Biblioteca que transforma um script Python numa página web. |
| **RunResponse** | O "pacote" de resposta do phidata: o texto e os detalhes da execução. |
| **Ticker** | O código de uma ação na bolsa (ex.: `AAPL`, Apple). |
| **yfinance** | Biblioteca que busca cotações e dados de empresas no Yahoo Finance. |
