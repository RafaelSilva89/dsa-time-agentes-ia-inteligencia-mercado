# Estudo de Caso 1 - Deploy de Time de Agentes de IA Para Análise de Inteligência de Mercado
# Web App (Streamlit) para testar o time de agentes

# Imports
import os
import socket
import altair as alt
import streamlit as st
import yfinance as yf
from dotenv import load_dotenv
from phi.agent import Agent
from phi.model.groq import Groq
from phi.tools.duckduckgo import DuckDuckGo
from phi.tools.yfinance import YFinanceTools

# Carrega as variáveis de ambiente (GROQ_API_KEY) do arquivo .env, se ele existir
if os.path.exists('.env'):
    load_dotenv()

# Configuração e estilos exclusivos da interface
st.set_page_config(page_title="Inteligência de Mercado | RRS", page_icon="📊", layout="wide")
st.markdown("""
<style>
    .block-container { max-width: 1480px; padding-top: 2rem; padding-bottom: 2rem; }
    [data-testid="stSidebar"] { border-right: 1px solid rgba(128, 144, 160, .16); }
    h1, h2, h3 { letter-spacing: -.035em; }
    .dsa-brand { display: flex; align-items: center; gap: 12px; margin-bottom: 26px; }
    .dsa-logo { background: #0e766e; color: white; border-radius: 12px;
        padding: 12px 10px; font-weight: 800; letter-spacing: -.04em; }
    .dsa-brand strong { display: block; font-size: 15px; }
    .dsa-brand small { opacity: .65; font-size: 12px; }
    .dsa-hero { background: linear-gradient(115deg, #101d32 0%, #12394a 70%, #125b59 100%);
        border: 1px solid #284959; border-radius: 20px; padding: 30px 34px;
        margin-bottom: 28px; color: #f8fafc; }
    .dsa-eyebrow { color: #83d9cf; font-size: 11px; font-weight: 700;
        letter-spacing: .15em; text-transform: uppercase; margin-bottom: 10px; }
    .dsa-hero h1 { color: #f8fafc; font-size: clamp(28px, 3vw, 40px);
        line-height: 1.15; padding: 0; margin: 0 0 10px; }
    .dsa-hero p { color: #c0d5de; margin: 0; max-width: 720px; font-size: 15px; }
    [data-testid="stMetric"] { border: 1px solid rgba(128, 144, 160, .22);
        border-radius: 14px; padding: 14px 16px; background: rgba(128, 144, 160, .045); }
    [data-testid="stMetricLabel"] { font-size: 12px; }
    [data-testid="stMetricValue"] { font-size: clamp(21px, 2vw, 30px); font-weight: 650; }
    [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
        background: #0e766e; border-color: #0e766e; color: white; border-radius: 10px; }
    [data-testid="stBaseButton-primary"]:hover,
    [data-testid="stBaseButton-primaryFormSubmit"]:hover { background: #095e58; border-color: #095e58; }
    [data-testid="stTextArea"] textarea { border-radius: 10px; line-height: 1.6; }
    .dsa-agent { border-left: 3px solid #2fa99b; padding: 2px 0 2px 12px; margin: 16px 0; }
    .dsa-agent strong { font-size: 14px; }
    .dsa-agent p { font-size: 12px; opacity: .7; line-height: 1.5; margin: 4px 0 0; }
    .dsa-empty { border: 1px dashed rgba(128, 144, 160, .4); border-radius: 16px;
        padding: 30px; text-align: center; background: rgba(128, 144, 160, .04); }
    .dsa-empty strong { display: block; font-size: 18px; margin-bottom: 7px; }
    .dsa-empty p { opacity: .65; margin: 0; font-size: 14px; }
    .dsa-footer { opacity: .55; font-size: 12px; text-align: center; margin-top: 30px; }
    @media (max-width: 768px) {
        .block-container { padding: 1rem; }
        .dsa-hero { padding: 24px; margin-bottom: 18px; }
        [data-testid="stMetricValue"] { font-size: 24px; }
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("""
    <div class="dsa-brand"><span class="dsa-logo">RRS</span>
        <div><strong>RRS Academy</strong><small>Estudo de caso 01 · Agentes de IA</small></div>
    </div>
    """, unsafe_allow_html=True)
    st.subheader("Painel de mercado")
    with st.form("filtros_mercado", border=False):
        simbolo = st.text_input("Ativo", value="AAPL", max_chars=25,
                               help="Código no Yahoo Finance. Exemplos: AAPL, MSFT, PETR4.SA.").strip().upper()
        periodos = {"1 mês": "1mo", "3 meses": "3mo", "6 meses": "6mo", "1 ano": "1y"}
        periodo = st.selectbox("Período", list(periodos), index=1)
        st.form_submit_button("Atualizar gráficos", use_container_width=True)
    st.caption("Estes filtros controlam os gráficos. A análise com IA segue o pedido escrito por você.")
    st.divider()
    st.subheader("Seu time de agentes")
    st.markdown("""
    <div class="dsa-agent"><strong>Analista Financeiro</strong>
        <p>Cotações, fundamentos e recomendações.<br>Fonte: Yahoo Finance</p></div>
    <div class="dsa-agent"><strong>Pesquisador Web</strong>
        <p>Notícias e informações recentes.<br>Fonte: DuckDuckGo</p></div>
    <div class="dsa-agent"><strong>Agente Líder</strong>
        <p>Coordena o time e reúne os resultados em um relatório.</p></div>
    """, unsafe_allow_html=True)
    st.divider()
    st.caption("IA Generativa comete erros. **Sempre valide as respostas e as fontes.**")
    if st.button("Suporte", use_container_width=True):
        st.write("Dúvidas? Envie um e-mail para: suporte@rrsacademy.com.br")

st.markdown("""
<div class="dsa-hero">
    <div class="dsa-eyebrow">RRS Academy · Estudo de caso 01</div>
    <h1>Inteligência de mercado</h1>
    <p>Acompanhe o mercado e transforme suas perguntas em análises com um time de agentes de IA.</p>
</div>
""", unsafe_allow_html=True)


# Dados usados somente na visualização; não alteram a tarefa nem o time de agentes.
@st.cache_data(ttl=900, max_entries=32, show_spinner=False)
def dsa_dados_graficos(simbolo, periodo):
    ativo = yf.Ticker(simbolo)
    historico = ativo.history(period=periodo, interval="1d", auto_adjust=True, timeout=10)
    if historico.empty or "Close" not in historico:
        raise ValueError("Sem histórico disponível para este ativo e período.")
    historico = historico.dropna(subset=["Close"])
    historico = historico[historico["Close"] > 0].copy()
    if historico.empty:
        raise ValueError("Sem cotações válidas para este ativo e período.")
    historico["Data"] = historico.index.tz_localize(None)
    moeda = (ativo.get_history_metadata() or {}).get("currency", "")
    return historico.reset_index(drop=True), moeda


def dsa_numero(valor, casas=2):
    return f"{valor:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def dsa_exibir_mercado(simbolo, periodo):
    st.subheader("Visão de mercado")
    st.caption(f"{simbolo or 'Selecione um ativo'} · {periodo} · Dados diários do Yahoo Finance")
    if not simbolo:
        st.info("Informe o código de um ativo na barra lateral para visualizar os gráficos.")
        return
    try:
        with st.spinner("Carregando dados do mercado..."):
            dados, moeda = dsa_dados_graficos(simbolo, periodos[periodo])
    except Exception:
        st.info("Os gráficos estão indisponíveis no momento. Confira o ativo e a conexão e clique em Atualizar gráficos. A análise com IA continua disponível.")
        return

    ultimo = float(dados["Close"].iloc[-1])
    variacao = (ultimo / float(dados["Close"].iloc[0]) - 1) * 100
    fechamento, desempenho, maxima = st.columns(3)
    fechamento.metric("Último fechamento", dsa_numero(ultimo), help=f"Valor ajustado · {moeda or 'moeda do ativo'}")
    desempenho.metric("Variação no período", f"{dsa_numero(variacao)}%" if len(dados) > 1 else "—",
                      help="Variação entre o primeiro e o último fechamento ajustado disponíveis.")
    maxima.metric("Maior fechamento", dsa_numero(dados["Close"].max()), help="Maior fechamento ajustado no período selecionado.")
    st.caption(f"Valores em {moeda or 'moeda do ativo'} · Última observação: {dados['Data'].iloc[-1]:%d/%m/%Y}")

    st.markdown("**Evolução da cotação**")
    base = alt.Chart(dados).encode(
        x=alt.X("Data:T", title=None, axis=alt.Axis(format="%d/%m", grid=False, tickCount=5)),
        y=alt.Y("Close:Q", title=moeda or "Cotação", scale=alt.Scale(zero=False)),
        tooltip=[alt.Tooltip("Data:T", title="Data", format="%d/%m/%Y"),
                 alt.Tooltip("Close:Q", title=f"Fechamento ajustado ({moeda or 'moeda do ativo'})", format=",.2f")],
    )
    area = base.mark_area(color="#14b8a6", opacity=.12)
    linha = base.mark_line(color="#14b8a6", strokeWidth=2.5, point=len(dados) == 1)
    cotacao = (area + linha).properties(height=210).interactive().configure_view(strokeWidth=0)
    st.altair_chart(cotacao, use_container_width=True)

    st.markdown("**Volume negociado**")
    if "Volume" in dados and dados["Volume"].notna().any() and dados["Volume"].sum() > 0:
        volume = alt.Chart(dados.dropna(subset=["Volume"])).mark_bar(
            color="#6686bc", cornerRadiusTopLeft=2, cornerRadiusTopRight=2,
        ).encode(
            x=alt.X("Data:T", title=None, axis=alt.Axis(format="%d/%m", grid=False, tickCount=5)),
            y=alt.Y("Volume:Q", title="Volume", axis=alt.Axis(format="~s", tickCount=3)),
            tooltip=[alt.Tooltip("Data:T", title="Data", format="%d/%m/%Y"),
                     alt.Tooltip("Volume:Q", title="Volume", format=",.0f")],
        ).properties(height=90).configure_view(strokeWidth=0)
        st.altair_chart(volume, use_container_width=True)
    else:
        st.caption("Volume não disponível para este ativo no período.")
    st.caption("Cotações ajustadas por dividendos e desdobramentos. Dados podem ter atraso; cache de 15 minutos.")

# Função para verificar conexão com a internet
def dsa_verificar_conexao():
    try:
        socket.create_connection(("www.google.com", 80), timeout=5)
        return True
    except OSError:
        return False

# Função que cria o time de agentes (mesma definição usada em dsa_agentes_v1.py e dsa_agentes_v2.py)
def dsa_cria_time_agentes(conexao_estabelecida):

    # Define o Agente Financeiro
    dsa_agente_financeiro = Agent(name="Analista Financeiro",
                                  model=Groq(id="openai/gpt-oss-120b"),
                                  tools=[YFinanceTools(stock_price=True,
                                                       analyst_recommendations=True,
                                                       stock_fundamentals=True)] if conexao_estabelecida else [],  # Evita erro se não houver conexão
                                  show_tool_calls=True,
                                  markdown=True,
                                  instructions=["Crie tabelas para comparações",
                                                "Gere os resultados com o idioma Português do Brasil"])

    # Define o Agente de Pesquisa
    dsa_agente_pesquisa = Agent(name="Pesquisador Web",
                                model=Groq(id="openai/gpt-oss-120b"),
                                tools=[DuckDuckGo()] if conexao_estabelecida else [],  # Evita erro se não houver conexão
                                show_tool_calls=True,
                                markdown=True,
                                instructions=["Inclua sempre as fontes das informações que você coleta",
                                              "Gere os resultados com o idioma Português do Brasil",
                                              "Use fontes confiáveis, você é um Analista de Pesquisa Sênior"])

    # Define o Time de Agentes
    dsa_time_agentes = Agent(team=[dsa_agente_financeiro, dsa_agente_pesquisa],
                             model=Groq(id="openai/gpt-oss-120b"),
                             show_tool_calls=True,
                             markdown=True,
                             instructions=["Inclua sempre a fonte das informações coletadas",
                                           "Crie tabelas para comparações",
                                           "Gere os resultados com o idioma Português do Brasil"])

    return dsa_time_agentes

# Área de trabalho: pedido da análise e gráficos independentes, lado a lado.
analise, mercado = st.columns([1, 1.8], gap="large")
with analise:
    with st.container(border=True, key="analise"):
        st.caption("PESQUISA ASSISTIDA POR IA")
        st.subheader("O que vamos analisar?")
        st.write("Defina sua pergunta. O time reúne dados financeiros e pesquisa as informações mais recentes.")
        tarefa = st.text_area(
            "Descreva a análise para o time de agentes",
            "Resumir as recomendações dos analistas sobre investimentos e compartilhar as informações mais recentes sobre a Apple.",
            height=190,
        )
        executar = st.button("Executar Análise", type="primary", use_container_width=True, icon="↗")
        st.caption("O relatório aparecerá abaixo e poderá ser baixado em formato de texto.")

        with st.expander("Ideias para sua análise"):
            st.markdown("""
- Compare os fundamentos da Apple e da Microsoft.
- Resuma as recomendações dos analistas sobre a Petrobras.
- Investigue as notícias recentes sobre a Nvidia.
""")

        if executar:
            # Verifica se a tarefa foi informada
            if not tarefa.strip():
                st.warning("Por favor, descreva a análise antes de executar.")
            else:
                # Verifica a conexão com a internet e alerta se as ferramentas ficarão indisponíveis
                conexao_estabelecida = dsa_verificar_conexao()
                if not conexao_estabelecida:
                    st.warning("Sem conexão com a internet! As ferramentas de busca e de dados financeiros ficarão indisponíveis.")

                with st.spinner("O time de agentes está preparando sua análise..."):
                    try:
                        # Cria o time de agentes e executa a tarefa
                        dsa_time_agentes = dsa_cria_time_agentes(conexao_estabelecida)
                        response = dsa_time_agentes.run(tarefa)

                        # Extrai somente o conteúdo relevante da resposta
                        resposta = response.get_content_as_string()

                        # Mantém o relatório visível ao interagir com os filtros dos gráficos.
                        st.session_state["dsa_relatorio"] = {"resposta": resposta, "tarefa": tarefa}
                        st.success("Análise concluída. Seu relatório está disponível abaixo.")
                    except Exception as e:
                        st.error(f"Erro ao executar o time de agentes: {e}")

with mercado:
    with st.container(border=True, key="mercado"):
        dsa_exibir_mercado(simbolo, periodo)

st.markdown("### Relatório de inteligência de mercado")
if "dsa_relatorio" in st.session_state:
    relatorio = st.session_state["dsa_relatorio"]
    with st.container(border=True):
        st.caption("ÚLTIMA ANÁLISE CONCLUÍDA")
        with st.expander("Pedido que gerou este relatório"):
            st.write(relatorio["tarefa"])
        st.markdown(relatorio["resposta"])
        # Mesmo conteúdo e formato de download da interface original.
        st.download_button("Download do Relatório",
                           "=== RELATÓRIO DE INTELIGÊNCIA DE MERCADO ===\n\n" + relatorio["resposta"],
                           file_name="resultados.txt",
                           mime="text/plain",
                           icon="📄")
else:
    st.markdown("""
    <div class="dsa-empty"><strong>Uma pergunta é o ponto de partida.</strong>
        <p>Descreva o que deseja investigar e clique em Executar Análise para ver seu relatório aqui.</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="dsa-footer">RRS Academy · Inteligência de mercado com agentes de IA</div>',
            unsafe_allow_html=True)
