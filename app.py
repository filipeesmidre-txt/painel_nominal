import streamlit as st
import os
import json
from streamlit_autorefresh import st_autorefresh

# Configuração da Página
st.set_page_config(page_title="PAINEL DE SENHAS", layout="wide")

# --- ESTILIZAÇÃO ---
st.markdown("""
    <style>
    .painel-box {
        padding: 40px; border-radius: 20px; text-align: center;
        border: 10px solid #333; margin-top: 20px;
    }
    .comum { background-color: #e3f2fd; color: #007bff; border-color: #007bff; }
    .pref { background-color: #ffebee; color: #dc3545; border-color: #dc3545; }
    .nominal { background-color: #f3e5f5; color: #6a1b9a; border-color: #6a1b9a; }
    .display-guiche { font-size: 70px !important; font-weight: bold; }
    .display-senha { font-size: 160px !important; font-weight: bold; line-height: 1.1; margin: 15px 0; }
    .tipo-label { font-size: 45px !important; font-weight: bold; text-transform: uppercase; }
    .footer {
        position: fixed; left: 0; bottom: 0; width: 100%;
        background-color: #222; color: white; text-align: center;
        padding: 15px; display: flex; justify-content: space-around; font-size: 22px;
    }
    .stButton>button { padding: 10px; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

# --- BANCO DE DADOS (JSON) ---
DB_FILE = "dados_senhas.json"

def carregar_dados():
    if not os.path.exists(DB_FILE):
        padrao = {"comum": 0, "pref": 0, "ultima": "000", "tipo": "---", "guiche": "-", "configurado": False}
        salvar_dados(padrao)
        return padrao
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except:
        return {"comum": 0, "pref": 0, "ultima": "000", "tipo": "---", "guiche": "-", "configurado": False}

def salvar_dados(dados_novos):
    with open(DB_FILE, "w") as f:
        json.dump(dados_novos, f)

dados = carregar_dados()

# --- FUNÇÃO DE ÁUDIO ---
def disparar_audio(texto):
    st.components.v1.html(f"""
        <script>
        function falar() {{
            window.speechSynthesis.cancel(); // Para chamadas anteriores se houver sobreposição
            var mensagem = new SpeechSynthesisUtterance('{texto}');
            mensagem.lang = 'pt-BR';
            mensagem.rate = 0.9;
            window.speechSynthesis.speak(mensagem);
        }}
        falar();
        </script>
    """, height=0)

# --- NAVEGAÇÃO ---
query_params = st.query_params
if "view" in query_params:
    st.session_state.modo = query_params["view"]

if 'modo' not in st.session_state:
    st.title("SISTEMA DE SENHAS")
    col1, col2 = st.columns(2)
    if col1.button("💻 ENTRAR COMO OPERADOR", use_container_width=True):
        st.session_state.modo = 'operador'
        st.rerun()
    
    url_painel = f"/?view=painel"
    col2.link_button("📺 ABRIR MODO PAINEL (TV/CLIENTE)", url_painel, use_container_width=True)
    st.stop()

# --- MODO OPERADOR ---
if st.session_state.modo == 'operador':
    if not dados.get("configurado", False):
        st.header("⚙️ Configuração Inicial do Dia")
        c1, c2 = st.columns(2)
        ini_c = c1.number_input("Iniciar Comum em:", min_value=0, value=0)
        ini_p = c2.number_input("Iniciar Preferencial em:", min_value=0, value=0)
        if st.button("Confirmar Início", use_container_width=True):
            dados["comum"] = ini_c
            dados["pref"] = ini_p
            dados["configurado"] = True
            salvar_dados(dados)
            st.rerun()
        st.stop()

    if 'meu_guiche' not in st.session_state:
        st.header("Identificação")
        g_sel = st.number_input("Número do seu Guichê:", min_value=1, max_value=20, value=1)
        if st.button("Acessar"):
            st.session_state.meu_guiche = int(g_sel)
            st.rerun()
        st.stop()

    st.subheader(f"Operador: Guichê {st.session_state.meu_guiche}")
    
    # Colunas de Chamada por Senha
    col_a, col_b = st.columns(2)
    if col_a.button("🔵 CHAMAR COMUM", use_container_width=True):
        dados["comum"] = int(dados["comum"]) + 1
        dados["ultima"] = f"{dados['comum']:03d}"
        dados["tipo"] = "COMUM"
        dados["guiche"] = st.session_state.meu_guiche
        salvar_dados(dados)
        st.rerun()

    if col_b.button("🔴 CHAMAR PREFERENCIAL", use_container_width=True):
        dados["pref"] = int(dados["pref"]) + 1
        dados["ultima"] = f"{dados['pref']:03d}"
        dados["tipo"] = "PREFERENCIAL"
        dados["guiche"] = st.session_state.meu_guiche
        salvar_dados(dados)
        st.rerun()

    st.divider()
    
    # Seção de Chamada Nominal
    st.subheader("👤 Chamada Nominal")
    nome_chamada = st.text_input("Digite o nome do cliente:", placeholder="Ex: João da Silva")
    if st.button("📢 CHAMAR NOME", use_container_width=True, type="primary"):
        if nome_chamada:
            dados["ultima"] = nome_chamada.upper()
            dados["tipo"] = "NOMINAL"
            dados["guiche"] = st.session_state.meu_guiche
            salvar_dados(dados)
            st.rerun()
        else:
            st.warning("Por favor, digite um nome.")

    if st.sidebar.button("🔄 Reiniciar Tudo"):
        salvar_dados({"comum": 0, "pref": 0, "ultima": "000", "tipo": "---", "guiche": "-", "configurado": False})
        st.rerun()

# --- MODO PAINEL ---
if st.session_state.modo == 'painel':
    st_autorefresh(interval=2000, key="refresh_painel")
    
    # Lógica de cores baseada no tipo
    tipo = dados.get('tipo', '---')
    classes_cor = {"COMUM": "comum", "PREFERENCIAL": "pref", "NOMINAL": "nominal"}
    cor_classe = classes_cor.get(tipo, "")
    
    # Layout do Painel
    st.markdown(f"""
        <div class="painel-box {cor_classe}">
            <div class="display-guiche">GUICHÊ {dados['guiche']}</div>
            <div style="font-size: 30px; font-weight: bold; margin-top:10px;">
                { 'CLIENTE' if tipo == 'NOMINAL' else 'SENHA' }
            </div>
            <div class="display-senha">{dados['ultima']}</div>
            <div class="tipo-label">{tipo}</div>
        </div>
    """, unsafe_allow_html=True)

    # Lógica de som
    if 'ultima_chamada_id' not in st.session_state:
        st.session_state.ultima_chamada_id = ""

    # Criamos um ID único baseado na senha/nome e no guichê para permitir chamar a mesma senha em guichês diferentes
    chamada_atual_id = f"{dados['ultima']}-{dados['guiche']}-{dados['tipo']}"

    if chamada_atual_id != st.session_state.ultima_chamada_id and tipo != "---":
        st.session_state.ultima_chamada_id = chamada_atual_id
        
        if tipo == "NOMINAL":
            texto_para_voz = f"Chamada nominal. {dados['ultima']}. Comparecer ao guichê {dados['guiche']}."
        else:
            texto_para_voz = f"Senha {tipo.lower()}. Número {dados['ultima']}. Guichê {dados['guiche']}."
        
        disparar_audio(texto_para_voz)

# RODAPÉ
st.markdown(f"""
    <div class="footer">
        <div>🔵 Comum: <b>C-{int(dados['comum']):03d}</b></div>
        <div>🔴 Preferencial: <b>P-{int(dados['pref']):03d}</b></div>
    </div>
""", unsafe_allow_html=True)
