import streamlit as st
import os
import json
from streamlit_autorefresh import st_autorefresh

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="PAINEL DE SENHAS PROFISSIONAL", layout="wide")

# --- ESTILIZAÇÃO CSS ---
st.markdown("""
    <style>
    .main { background-color: #1a1a1a; }
    .painel-box {
        padding: 40px; border-radius: 30px; text-align: center;
        border: 15px solid #333; margin-top: 10px;
        box-shadow: 0px 10px 30px rgba(0,0,0,0.5);
    }
    .comum { background-color: #007bff; color: white; border-color: #0056b3; }
    .pref { background-color: #dc3545; color: white; border-color: #a71d2a; }
    .nominal { background-color: #6f42c1; color: white; border-color: #563d7c; }
    .display-guiche { font-size: 80px !important; font-weight: bold; text-transform: uppercase; letter-spacing: 5px; }
    .display-senha { font-size: 180px !important; font-weight: bold; line-height: 1; margin: 20px 0; font-family: monospace; }
    .tipo-label { font-size: 50px !important; font-weight: bold; text-transform: uppercase; opacity: 0.9; }
    .footer {
        position: fixed; left: 0; bottom: 0; width: 100%;
        background-color: #222; color: white; text-align: center;
        padding: 15px; display: flex; justify-content: space-around; font-size: 25px;
        border-top: 3px solid #444;
    }
    .stButton>button { height: 60px; font-size: 20px !important; font-weight: bold !important; border-radius: 10px; }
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

# --- FUNÇÃO DE ÁUDIO (CORRIGIDA PARA NAVEGADORES) ---
def disparar_audio(texto):
    # O segredo aqui é o cancel() e o uso de eventos para destravar o som
    st.components.v1.html(f"""
        <script>
        function falar() {{
            window.speechSynthesis.cancel(); 
            var msg = new SpeechSynthesisUtterance('{texto}');
            msg.lang = 'pt-BR';
            msg.rate = 0.9;
            msg.pitch = 1.0;
            window.speechSynthesis.speak(msg);
        }}
        
        // Tenta falar imediatamente
        falar();
        
        // Listener para destravar caso o navegador tenha bloqueado autoplay
        window.parent.document.addEventListener('mousedown', function() {{
            falar();
        }}, {{ once: true }});
        </script>
    """, height=0)

# --- NAVEGAÇÃO ---
query_params = st.query_params
if "view" in query_params:
    st.session_state.modo = query_params["view"]

if 'modo' not in st.session_state:
    st.title("🚀 SISTEMA DE ATENDIMENTO")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💻 ACESSAR PAINEL DO OPERADOR", use_container_width=True):
            st.session_state.modo = 'operador'
            st.rerun()
    with col2:
        url_painel = f"/?view=painel"
        st.link_button("📺 ABRIR VISUALIZAÇÃO DA TV", url_painel, use_container_width=True)
    st.stop()

# --- MODO OPERADOR ---
if st.session_state.modo == 'operador':
    st.header(f"🎮 Controle do Operador")
    
    if not dados.get("configurado", False):
        st.info("Configuração inicial necessária")
        c1, c2 = st.columns(2)
        ini_c = c1.number_input("Iniciar Comum em:", 0, 999, 0)
        ini_p = c2.number_input("Iniciar Preferencial em:", 0, 999, 0)
        if st.button("Confirmar Início", use_container_width=True):
            dados.update({"comum": ini_c, "pref": ini_p, "configurado": True})
            salvar_dados(dados)
            st.rerun()
        st.stop()

    if 'meu_guiche' not in st.session_state:
        g_sel = st.number_input("Número do seu Guichê:", 1, 50, 1)
        if st.button("Entrar no Guichê"):
            st.session_state.meu_guiche = int(g_sel)
            st.rerun()
        st.stop()

    st.success(f"Logado no Guichê {st.session_state.meu_guiche}")
    
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🔵 CHAMAR PRÓXIMO COMUM", use_container_width=True):
            dados["comum"] = int(dados["comum"]) + 1
            dados.update({"ultima": f"{dados['comum']:03d}", "tipo": "COMUM", "guiche": st.session_state.meu_guiche})
            salvar_dados(dados)
            st.rerun()

    with col_b:
        if st.button("🔴 CHAMAR PRÓXIMO PREFERENCIAL", use_container_width=True):
            dados["pref"] = int(dados["pref"]) + 1
            dados.update({"ultima": f"{dados['pref']:03d}", "tipo": "PREFERENCIAL", "guiche": st.session_state.meu_guiche})
            salvar_dados(dados)
            st.rerun()

    st.divider()
    st.subheader("👤 Chamada por Nome")
    nome_input = st.text_input("Nome do Cliente:", placeholder="Digite o nome aqui...")
    if st.button("📢 CHAMAR NOME AGORA", use_container_width=True, type="primary"):
        if nome_input:
            dados.update({"ultima": nome_input.upper(), "tipo": "NOMINAL", "guiche": st.session_state.meu_guiche})
            salvar_dados(dados)
            st.rerun()

    if st.sidebar.button("⚠️ Reiniciar Sistema"):
        salvar_dados({"comum": 0, "pref": 0, "ultima": "000", "tipo": "---", "guiche": "-", "configurado": False})
        st.rerun()

# --- MODO PAINEL (TV) ---
elif st.session_state.modo == 'painel':
    st_autorefresh(interval=2000, key="refresh_painel")
    
    tipo = dados.get('tipo', '---')
    cor_map = {"COMUM": "comum", "PREFERENCIAL": "pref", "NOMINAL": "nominal"}
    classe_cor = cor_map.get(tipo, "")
    
    # Interface do Painel
    st.markdown(f"""
        <div class="painel-box {classe_cor}">
            <div class="display-guiche">GUICHÊ {dados['guiche']}</div>
            <div style="font-size: 35px; font-weight: bold; margin-top:20px; color: #eee;">
                { 'IDENTIFICAÇÃO' if tipo == 'NOMINAL' else 'SENHA' }
            </div>
            <div class="display-senha">{dados['ultima']}</div>
            <div class="tipo-label">{tipo}</div>
        </div>
        <p style='text-align:center; color:gray; margin-top:20px;'>Clique em qualquer lugar da tela se o som não sair.</p>
    """, unsafe_allow_html=True)

    # Lógica de Áudio (Baseada em ID único para permitir repetir chamadas)
    id_atual = f"{dados['ultima']}-{dados['guiche']}-{dados['tipo']}"
    if 'id_vocal' not in st.session_state:
        st.session_state.id_vocal = ""

    if id_atual != st.session_state.id_vocal and tipo != "---":
        st.session_state.id_vocal = id_atual
        if tipo == "NOMINAL":
            texto = f"Atenção. {dados['ultima']}. Comparecer ao guichê {dados['guiche']}."
        else:
            texto = f"Senha {tipo.lower()}. Número {dados['ultima']}. Guichê {dados['guiche']}."
        disparar_audio(texto)

# --- RODAPÉ FIXO ---
st.markdown(f"""
    <div class="footer">
        <div>🔵 COMUM: <b>C-{int(dados['comum']):03d}</b></div>
        <div>🔴 PREFERENCIAL: <b>P-{int(dados['pref']):03d}</b></div>
        <div>📍 GUICHÊ ATUAL: <b>{dados['guiche']}</b></div>
    </div>
""", unsafe_allow_html=True)
