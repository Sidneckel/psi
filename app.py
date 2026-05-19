import streamlit as st
from pdf_report import gerar_pdf
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(
    page_title="PSI-SI | Diagnóstico de Conformidade",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/style.css")) as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

from data import CONTROLES_27001_27002, CONTROLES_27701
from storage import load_auditorias, save_auditoria, delete_auditoria
from utils import calcular_stats_total, calcular_stats_grupos, percentual_conformidade, total_controles
from charts import (chart_pizza_total, chart_barras_grupos,
                    chart_percentual_grupos, chart_evolucao, chart_comparativo)
import pandas as pd
from datetime import date

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🛡️ PSI-SI")
    st.markdown("*Sistema de Diagnóstico de Conformidade*")
    st.markdown("---")
    pagina = st.radio("Navegação", [
        "🏠 Início",
        "📋 Nova Auditoria — 27001",
        "📋 Nova Auditoria — 27701",
        "📊 Dashboard",
        "📈 Comparativo",
        "📄 Relatórios",
        "🗑️ Gerenciar Auditorias",
    ])
    st.markdown("---")
    auditorias = load_auditorias()
    st.markdown(f"**{len(auditorias)}** auditoria(s) armazenada(s)")
    st.caption("PSI — IFC Araquari · 2026")


# ══════════════════════════════════════════════════════════════════════════════
# INÍCIO
# ══════════════════════════════════════════════════════════════════════════════
if pagina == "🏠 Início":
    st.markdown("""
    <div class='main-header'>
        <h1>🛡️ PSI-SI — Diagnóstico de Conformidade</h1>
        <p>Sistema de avaliação de conformidade ISO/IEC 27001 · 27002 · 27701</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    t27001 = len([a for a in auditorias if a.get("norma") == "27001"])
    t27701 = len([a for a in auditorias if a.get("norma") == "27701"])
    col1.metric("Auditorias 27001", t27001)
    col2.metric("Auditorias 27701", t27701)
    col3.metric("Controles 27001/27002", total_controles("27001"))
    col4.metric("Controles 27701", total_controles("27701"))

    st.markdown("---")
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("### 📌 ISO/IEC 27001 + 27002")
        st.info("Avaliação do Sistema de Gestão de Segurança da Informação (SGSI).\n\n"
                "Utiliza os **93 controles** da ISO 27002:2022 agrupados em 4 categorias:\n"
                "- Organizacionais (37)\n- Pessoas (8)\n- Físicos (14)\n- Tecnológicos (34)")
    with col_b:
        st.markdown("### 🔒 ISO/IEC 27701")
        st.info("Avaliação do Sistema de Gestão de Informações de Privacidade (SGPI).\n\n"
                "Controles para **controladores** e **operadores** de Dados Pessoais (DP),\n"
                "alinhado à LGPD e ao RGPD.")

    if auditorias:
        st.markdown("---")
        st.markdown("### 📅 Últimas Auditorias")
        rows = []
        for a in sorted(auditorias, key=lambda x: x.get("criado_em",""), reverse=True)[:5]:
            s = a.get("stats_total") or calcular_stats_total(a.get("respostas",{}))
            rows.append({
                "Empresa": a.get("empresa","—"),
                "Norma": a.get("norma","—"),
                "Data Auditoria": a.get("data_auditoria","—"),
                "Auditor": a.get("auditor","—"),
                "Conformidade": f"{percentual_conformidade(s)}%",
                "Controles": sum(s.values()),
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# NOVA AUDITORIA
# ══════════════════════════════════════════════════════════════════════════════
elif pagina in ["📋 Nova Auditoria — 27001", "📋 Nova Auditoria — 27701"]:
    norma = "27001" if "27001" in pagina else "27701"
    titulo_norma = "ISO/IEC 27001 + 27002" if norma == "27001" else "ISO/IEC 27701"
    controles = CONTROLES_27001_27002 if norma == "27001" else CONTROLES_27701

    st.markdown(f"""
    <div class='main-header'>
        <h1>📋 Nova Auditoria — {titulo_norma}</h1>
        <p>Preencha as informações e avalie cada controle</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 📝 Identificação da Auditoria")
    col1, col2 = st.columns(2)
    with col1:
        empresa = st.text_input("🏢 Nome da Empresa / Organização",
                                placeholder="Ex: IFC - Campus Araquari")
        auditor = st.text_input("👤 Nome do Auditor",
                                placeholder="Ex: Sidiclei Neckel")
    with col2:
        data_auditoria = st.date_input("📅 Data da Auditoria", value=date.today())
        cenario = st.text_area("📌 Cenário / Escopo da Auditoria", height=68,
                               placeholder="Ex: Auditoria inicial de conformidade para implantação do SGSI...")

    st.markdown("---")
    st.markdown("### 🔍 Avaliação dos Controles")

    chave = f"respostas_{norma}"
    if chave not in st.session_state:
        st.session_state[chave] = {}

    respostas = st.session_state[chave]
    opcoes_status = ["Conforme", "Não Conforme", "Não Aplica"]

    for grupo, lista in controles.items():
        conformes_g = sum(1 for c,_ in lista if respostas.get(c,{}).get("status")=="Conforme")
        with st.expander(f"**{grupo}** ({len(lista)} controles) | ✅ {conformes_g} conformes", expanded=False):
            for codigo, nome in lista:
                val = respostas.get(codigo, {})
                col_id, col_nome, col_status, col_and = st.columns([1, 4, 2, 2])
                with col_id:
                    st.markdown(f"`{codigo}`")
                with col_nome:
                    st.markdown(f"<small>{nome}</small>", unsafe_allow_html=True)
                with col_status:
                    status = st.selectbox("", opcoes_status,
                                          index=opcoes_status.index(val.get("status","Não Aplica")),
                                          key=f"s_{norma}_{codigo}", label_visibility="collapsed")
                with col_and:
                    em_and = False
                    if status == "Não Conforme":
                        em_and = st.checkbox("Em andamento?", value=val.get("em_andamento", False),
                                             key=f"a_{norma}_{codigo}")
                    else:
                        st.markdown("")
                respostas[codigo] = {"status": status, "em_andamento": em_and}

    st.session_state[chave] = respostas

    st.markdown("---")
    st.markdown("### 📊 Resumo Parcial")
    stats = calcular_stats_total(respostas)
    pct = percentual_conformidade(stats)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("✅ Conformes", stats.get("Conforme",0))
    c2.metric("❌ Não Conformes", stats.get("Não Conforme",0))
    c3.metric("🔄 Em Andamento", stats.get("Em Andamento",0))
    c4.metric("⬜ Não Aplica", stats.get("Não Aplica",0))
    c5.metric("🎯 % Conformidade", f"{pct}%")
    st.progress(min(pct / 100, 1.0))

    st.markdown("---")
    col_salvar, col_limpar, _ = st.columns([1, 1, 4])
    with col_salvar:
        if st.button("💾 Salvar Auditoria", type="primary"):
            if not empresa.strip():
                st.error("⚠️ Informe o nome da empresa!")
            elif sum(stats.values()) == 0:
                st.error("⚠️ Avalie pelo menos um controle!")
            else:
                grupos_stats = calcular_stats_grupos(respostas, norma)
                aid = save_auditoria({
                    "norma": norma, "empresa": empresa.strip(),
                    "auditor": auditor.strip(), "data_auditoria": str(data_auditoria),
                    "cenario": cenario.strip(), "respostas": respostas,
                    "stats_total": stats, "stats_grupos": grupos_stats,
                })
                st.success(f"✅ Auditoria salva! ID: `{aid}`")
                st.session_state[chave] = {}
                st.rerun()
    with col_limpar:
        if st.button("🗑️ Limpar Formulário"):
            st.session_state[chave] = {}
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "📊 Dashboard":
    st.markdown("""
    <div class='main-header'>
        <h1>📊 Dashboard de Conformidade</h1>
        <p>Visão consolidada das auditorias realizadas</p>
    </div>
    """, unsafe_allow_html=True)

    auditorias = load_auditorias()
    if not auditorias:
        st.warning("Nenhuma auditoria encontrada. Realize uma auditoria primeiro.")
        st.stop()

    col_f1, col_f2 = st.columns(2)
    norma_filter = col_f1.selectbox("Norma", ["Todas", "27001", "27701"])
    empresas = ["Todas"] + sorted(set(a.get("empresa","") for a in auditorias))
    empresa_filter = col_f2.selectbox("Empresa", empresas)

    auds = auditorias
    if norma_filter != "Todas":
        auds = [a for a in auds if a.get("norma") == norma_filter]
    if empresa_filter != "Todas":
        auds = [a for a in auds if a.get("empresa") == empresa_filter]

    if not auds:
        st.warning("Nenhuma auditoria para os filtros selecionados.")
        st.stop()

    aud = sorted(auds, key=lambda x: x.get("data_auditoria",""), reverse=True)[0]
    stats = aud.get("stats_total") or calcular_stats_total(aud.get("respostas",{}))
    grupos_stats = aud.get("stats_grupos") or calcular_stats_grupos(aud.get("respostas",{}), aud.get("norma","27001"))
    pct = percentual_conformidade(stats)

    st.info(f"**{aud.get('empresa')}** | {aud.get('data_auditoria')} | Norma: {aud.get('norma')} | Auditor: {aud.get('auditor','—')}")
    st.markdown("---")

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("🎯 Conformidade", f"{pct}%")
    c2.metric("✅ Conformes", stats.get("Conforme",0))
    c3.metric("❌ Não Conformes", stats.get("Não Conforme",0))
    c4.metric("🔄 Em Andamento", stats.get("Em Andamento",0))
    c5.metric("⬜ Não Aplica", stats.get("Não Aplica",0))
    st.progress(min(pct / 100, 1.0))
    st.markdown("---")

    col_g1, col_g2 = st.columns([1, 2])
    with col_g1:
        st.plotly_chart(chart_pizza_total(stats), use_container_width=True)
    with col_g2:
        st.plotly_chart(chart_barras_grupos(grupos_stats), use_container_width=True)

    st.plotly_chart(chart_percentual_grupos(grupos_stats), use_container_width=True)

    st.markdown("### 📋 Detalhamento por Grupo")
    rows = []
    for grupo, gs in grupos_stats.items():
        ap = sum(gs.values()) - gs.get("Não Aplica",0)
        pct_g = round(gs.get("Conforme",0)/ap*100,1) if ap else 0
        rows.append({
            "Grupo": grupo, "✅ Conformes": gs.get("Conforme",0),
            "❌ Não Conformes": gs.get("Não Conforme",0),
            "🔄 Em Andamento": gs.get("Em Andamento",0),
            "⬜ Não Aplica": gs.get("Não Aplica",0),
            "% Conformidade": f"{pct_g}%"
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# COMPARATIVO
# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "📈 Comparativo":
    st.markdown("""
    <div class='main-header'>
        <h1>📈 Comparativo de Auditorias</h1>
        <p>Evolução da conformidade ao longo do tempo</p>
    </div>
    """, unsafe_allow_html=True)

    auditorias = load_auditorias()
    if not auditorias:
        st.warning("Nenhuma auditoria encontrada.")
        st.stop()

    norma_comp = st.selectbox("Norma para comparativo", ["27001", "27701"])
    auds_norma = [a for a in auditorias if a.get("norma") == norma_comp]

    if not auds_norma:
        st.warning(f"Nenhuma auditoria para a norma {norma_comp}.")
        st.stop()

    historico = []
    for a in sorted(auds_norma, key=lambda x: x.get("data_auditoria","")):
        s = a.get("stats_total") or calcular_stats_total(a.get("respostas",{}))
        historico.append({"data_auditoria": a["data_auditoria"], "stats_total": s,
                          "empresa": a.get("empresa",""), "id": a.get("id","")})

    st.plotly_chart(chart_evolucao(historico, norma_comp), use_container_width=True)

    if len(auds_norma) >= 2:
        st.markdown("---")
        st.markdown("### 🔀 Comparar Duas Auditorias")
        opcoes = {f"{a.get('empresa')} — {a.get('data_auditoria')} (ID:{a.get('id','')[:8]})": a
                  for a in auds_norma}
        labels = list(opcoes.keys())
        col1, col2 = st.columns(2)
        sel1 = col1.selectbox("Auditoria A (base)", labels, index=0)
        sel2 = col2.selectbox("Auditoria B (comparação)", labels, index=min(1, len(labels)-1))

        aud1 = opcoes[sel1]; aud2 = opcoes[sel2]
        gs1 = aud1.get("stats_grupos") or calcular_stats_grupos(aud1.get("respostas",{}), norma_comp)
        gs2 = aud2.get("stats_grupos") or calcular_stats_grupos(aud2.get("respostas",{}), norma_comp)
        st.plotly_chart(chart_comparativo(aud1, aud2, gs1, gs2), use_container_width=True)

        rows = []
        for grupo in gs1:
            s1 = gs1[grupo]; s2 = gs2.get(grupo, {})
            a1 = sum(s1.values()) - s1.get("Não Aplica",0)
            a2 = sum(s2.values()) - s2.get("Não Aplica",0)
            p1 = round(s1.get("Conforme",0)/a1*100,1) if a1 else 0
            p2 = round(s2.get("Conforme",0)/a2*100,1) if a2 else 0
            delta = round(p2 - p1, 1)
            rows.append({"Grupo": grupo,
                         f"% {aud1['data_auditoria']}": f"{p1}%",
                         f"% {aud2['data_auditoria']}": f"{p2}%",
                         "Δ Evolução": f"{'+'if delta>=0 else ''}{delta}%"})
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("Realize mais de uma auditoria para habilitar o comparativo detalhado.")


# ══════════════════════════════════════════════════════════════════════════════
# RELATÓRIOS
# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "📄 Relatórios":
    st.markdown("""
    <div class='main-header'>
        <h1>📄 Relatórios de Conformidade</h1>
        <p>Relatórios parciais por grupo ou completos, com exportação em PDF</p>
    </div>
    """, unsafe_allow_html=True)

    auditorias = load_auditorias()
    if not auditorias:
        st.warning("Nenhuma auditoria encontrada.")
        st.stop()

    opcoes_aud = {
        f"{a.get('empresa')} — {a.get('norma')} — {a.get('data_auditoria')} (ID:{a.get('id','')[:8]})": a
        for a in sorted(auditorias, key=lambda x: x.get("data_auditoria",""), reverse=True)
    }
    sel = st.selectbox("Selecione a auditoria", list(opcoes_aud.keys()))
    aud = opcoes_aud[sel]
    norma = aud.get("norma","27001")
    controles = CONTROLES_27001_27002 if norma == "27001" else CONTROLES_27701
    respostas = aud.get("respostas", {})
    stats = aud.get("stats_total") or calcular_stats_total(respostas)
    grupos_stats = aud.get("stats_grupos") or calcular_stats_grupos(respostas, norma)
    pct = percentual_conformidade(stats)

    col_t1, col_t2 = st.columns(2)
    tipo_rel = col_t1.radio("Tipo de Relatório", ["Completo", "Parcial por Grupo"])
    comparativo = col_t2.checkbox("Incluir comparativo com auditoria anterior")

    grupo_sel = None
    if tipo_rel == "Parcial por Grupo":
        grupo_sel = st.selectbox("Selecione o grupo", list(controles.keys()))

    st.markdown("---")

    # ── Cabeçalho do relatório na tela ────────────────────────────────────────
    st.markdown(f"""
## 📋 Relatório de Conformidade — {aud.get('norma')}
| Campo | Valor |
|---|---|
| **Empresa** | {aud.get('empresa','—')} |
| **Auditor** | {aud.get('auditor','—')} |
| **Data** | {aud.get('data_auditoria','—')} |
| **Cenário** | {aud.get('cenario','—')} |
| **Conformidade Geral** | **{pct}%** |
""")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("✅ Conformes", stats.get("Conforme",0))
    c2.metric("❌ Não Conformes", stats.get("Não Conforme",0))
    c3.metric("🔄 Em Andamento", stats.get("Em Andamento",0))
    c4.metric("⬜ Não Aplica", stats.get("Não Aplica",0))
    st.progress(min(pct / 100, 1.0))

    col_v1, col_v2 = st.columns([1, 2])
    with col_v1:
        st.plotly_chart(chart_pizza_total(stats), use_container_width=True)
    with col_v2:
        st.plotly_chart(chart_percentual_grupos(grupos_stats), use_container_width=True)

    # ── Controles na tela ─────────────────────────────────────────────────────
    grupos_exibir = (
        {grupo_sel: controles[grupo_sel]}
        if tipo_rel == "Parcial por Grupo" and grupo_sel
        else controles
    )

    for grupo, lista in grupos_exibir.items():
        gs = grupos_stats.get(grupo, {})
        ap = sum(gs.values()) - gs.get("Não Aplica",0)
        pg = round(gs.get("Conforme",0)/ap*100,1) if ap else 0
        st.markdown(f"### {grupo}")
        st.caption(f"Conformidade: **{pg}%** | {gs.get('Conforme',0)} conformes / {ap} aplicáveis")
        rows = []
        for codigo, nome in lista:
            v = respostas.get(codigo, {})
            status = v.get("status", "Não Aplica")
            em_and = v.get("em_andamento", False)
            if status == "Conforme":
                icone = "✅ Conforme"
            elif status == "Não Conforme" and em_and:
                icone = "🔄 Em Andamento"
            elif status == "Não Conforme":
                icone = "❌ Não Conforme"
            else:
                icone = "⬜ Não Aplica"
            rows.append({"Código": codigo, "Controle": nome, "Status": icone})
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    # ── Não conformidades na tela ─────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### ⚠️ Não Conformidades Identificadas")
    nc_rows = []
    for grupo, lista in grupos_exibir.items():
        for codigo, nome in lista:
            v = respostas.get(codigo, {})
            if v.get("status") == "Não Conforme":
                nc_rows.append({
                    "Grupo": grupo.split(" - ")[0],
                    "Código": codigo,
                    "Controle": nome,
                    "Em Andamento": "🔄 Sim" if v.get("em_andamento") else "❌ Não"
                })
    if nc_rows:
        st.dataframe(pd.DataFrame(nc_rows), use_container_width=True, hide_index=True)
    else:
        st.success("🎉 Nenhuma não conformidade no escopo selecionado!")

    # ── Comparativo na tela ───────────────────────────────────────────────────
    if comparativo:
        auds_ant_lista = sorted(
            [a for a in auditorias if a.get("norma")==norma and a.get("id")!=aud.get("id")],
            key=lambda x: x.get("data_auditoria",""), reverse=True
        )
        if auds_ant_lista:
            aud_ant = auds_ant_lista[0]
            st.markdown("---")
            st.markdown(f"### 📈 Comparativo com auditoria de {aud_ant.get('data_auditoria')}")
            gs_ant = aud_ant.get("stats_grupos") or calcular_stats_grupos(aud_ant.get("respostas",{}), norma)
            st.plotly_chart(chart_comparativo(aud_ant, aud, gs_ant, grupos_stats), use_container_width=True)
        else:
            st.info("Nenhuma auditoria anterior disponível para comparação.")

    # ── EXPORTAR PDF ──────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📥 Exportar Relatório em PDF")

    col_pdf1, col_pdf2 = st.columns(2)
    with col_pdf1:
        incluir_comp_pdf = st.checkbox("📈 Incluir comparativo no PDF", value=False, key="pdf_comp")
    with col_pdf2:
        tipo_rel_pdf = st.radio(
            "Escopo do PDF",
            ["Completo", "Somente grupo selecionado"],
            key="pdf_escopo", horizontal=True
        )

    aud_ant_pdf = None
    if incluir_comp_pdf:
        auds_ant_pdf = sorted(
            [a for a in auditorias if a.get("norma")==norma and a.get("id")!=aud.get("id")],
            key=lambda x: x.get("data_auditoria",""), reverse=True
        )
        if auds_ant_pdf:
            aud_ant_pdf = auds_ant_pdf[0]
            st.info(f"📊 Comparativo com auditoria de **{aud_ant_pdf.get('data_auditoria')}** "
                    f"({aud_ant_pdf.get('empresa','')})")
        else:
            st.warning("Nenhuma auditoria anterior disponível para comparativo.")

    grupos_pdf = None
    if tipo_rel_pdf == "Somente grupo selecionado" and grupo_sel:
        grupos_pdf = {grupo_sel: controles[grupo_sel]}

    if st.button("📄 Gerar e Baixar PDF", type="primary", key="btn_pdf"):
        with st.spinner("Gerando PDF com gráficos... aguarde."):
            try:
                pdf_bytes = gerar_pdf(
                    aud=aud,
                    stats=stats,
                    grupos_stats=grupos_stats,
                    controles_dict=controles,
                    grupos_exibir=grupos_pdf,
                    aud_anterior=aud_ant_pdf,
                )
                nome_arq = (
                    f"relatorio_PSI-SI_{aud.get('norma','')}_"
                    f"{aud.get('empresa','').replace(' ','_')}_"
                    f"{aud.get('data_auditoria','')}.pdf"
                )
                st.download_button(
                    label="⬇️ Clique aqui para baixar o PDF",
                    data=pdf_bytes,
                    file_name=nome_arq,
                    mime="application/pdf",
                    key="download_pdf",
                )
                st.success("✅ PDF gerado com sucesso!")
            except Exception as e:
                st.error(f"❌ Erro ao gerar PDF: {e}")
                st.exception(e)


# ══════════════════════════════════════════════════════════════════════════════
# GERENCIAR AUDITORIAS
# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "🗑️ Gerenciar Auditorias":
    st.markdown("""
    <div class='main-header'>
        <h1>🗑️ Gerenciar Auditorias</h1>
        <p>Visualize e exclua auditorias armazenadas</p>
    </div>
    """, unsafe_allow_html=True)

    auditorias = load_auditorias()
    if not auditorias:
        st.warning("Nenhuma auditoria armazenada.")
        st.stop()

    for a in sorted(auditorias, key=lambda x: x.get("data_auditoria",""), reverse=True):
        s = a.get("stats_total") or calcular_stats_total(a.get("respostas",{}))
        pct = percentual_conformidade(s)
        col1, col2, col3, col4, col5 = st.columns([3,1,1,1,1])
        col1.markdown(f"**{a.get('empresa','—')}** — {a.get('norma')} — {a.get('data_auditoria')}")
        col2.markdown(f"*{a.get('auditor','—')}*")
        col3.markdown(f"🎯 **{pct}%**")
        col4.markdown(f"`{a.get('id','')[:8]}`")
        with col5:
            if st.button("🗑️ Excluir", key=f"del_{a.get('id')}"):
                delete_auditoria(a.get("id"))
                st.success("Auditoria excluída!")
                st.rerun()
        st.markdown("---")
