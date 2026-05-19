import plotly.graph_objects as go

COLORS = {"Conforme":"#22c55e","Não Conforme":"#ef4444","Em Andamento":"#f59e0b","Não Aplica":"#64748b"}
DARK_BG = "#0f1923"
CARD_BG = "#1a2332"
TEXT = "#e8f4f8"
GRID = "rgba(100,180,255,0.08)"

def _layout(fig, title, height=320, margin=None):
    m = margin or dict(t=50,b=20,l=20,r=20)
    fig.update_layout(
        title=dict(text=title, font=dict(size=16,color=TEXT)),
        paper_bgcolor=DARK_BG, plot_bgcolor=DARK_BG, font=dict(color=TEXT),
        legend=dict(font=dict(color=TEXT), bgcolor=CARD_BG, bordercolor="rgba(100,180,255,0.15)"),
        margin=m, height=height,
    )
    return fig

def chart_pizza_total(stats, title="Conformidade Total"):
    labels = [k for k,v in stats.items() if v>0]
    values = [v for v in stats.values() if v>0]
    colors = [COLORS.get(l,"#888") for l in labels]
    total = sum(stats.values())
    pct = round(stats.get("Conforme",0)/total*100,1) if total else 0
    fig = go.Figure(go.Pie(
        labels=labels, values=values,
        marker=dict(colors=colors, line=dict(color=DARK_BG,width=2)),
        hole=0.55, textinfo="percent+label",
        textfont=dict(size=13,color=TEXT),
        hovertemplate="<b>%{label}</b><br>%{value} (%{percent})<extra></extra>",
    ))
    fig.add_annotation(text=f"<b>{pct}%</b><br><span style='font-size:11px'>Conformidade</span>",
                       x=0.5,y=0.5,showarrow=False,font=dict(size=18,color=TEXT),align="center")
    return _layout(fig, title, 320)

def chart_barras_grupos(grupos_stats, title="Conformidade por Grupo de Controles"):
    nomes,conf,nc,ea,na=[],[],[],[],[]
    for g,s in grupos_stats.items():
        nomes.append(g.split(" - ")[0])
        conf.append(s.get("Conforme",0)); nc.append(s.get("Não Conforme",0))
        ea.append(s.get("Em Andamento",0)); na.append(s.get("Não Aplica",0))
    fig = go.Figure()
    for label,vals,color in [("Conforme",conf,COLORS["Conforme"]),
                               ("Não Conforme",nc,COLORS["Não Conforme"]),
                               ("Em Andamento",ea,COLORS["Em Andamento"]),
                               ("Não Aplica",na,COLORS["Não Aplica"])]:
        fig.add_trace(go.Bar(name=label,x=nomes,y=vals,marker_color=color))
    fig.update_layout(barmode="stack",
        xaxis=dict(gridcolor=GRID,color=TEXT), yaxis=dict(gridcolor=GRID,color=TEXT))
    return _layout(fig, title, 360, dict(t=50,b=90,l=40,r=10))

def chart_percentual_grupos(grupos_stats, title="% Conformidade por Grupo"):
    nomes,pcts=[],[]
    for g,s in grupos_stats.items():
        total=sum(s.values()); ap=total-s.get("Não Aplica",0)
        nomes.append(g.split(" - ")[0])
        pcts.append(round(s.get("Conforme",0)/ap*100,1) if ap else 0)
    cores=["#22c55e" if p>=70 else "#f59e0b" if p>=40 else "#ef4444" for p in pcts]
    fig=go.Figure(go.Bar(x=pcts,y=nomes,orientation='h',
        marker=dict(color=cores,line=dict(color=DARK_BG,width=1)),
        text=[f"{p}%" for p in pcts],textposition='inside',
        textfont=dict(color="white",size=12),
        hovertemplate="<b>%{y}</b><br>%{x}%<extra></extra>"))
    fig.add_vline(x=70,line_dash="dash",line_color="rgba(255,255,255,0.3)",
                  annotation_text="Meta 70%",annotation_font_color=TEXT)
    fig.update_layout(xaxis=dict(gridcolor=GRID,color=TEXT,range=[0,105]),
                      yaxis=dict(gridcolor=GRID,color=TEXT))
    return _layout(fig, title, max(300,len(nomes)*42+80), dict(t=50,b=20,l=10,r=70))

def chart_evolucao(historico, norma):
    datas=[h["data_auditoria"] for h in historico]
    pcts=[]
    for h in historico:
        s=h["stats_total"]; total=sum(s.values())
        pcts.append(round(s.get("Conforme",0)/total*100,1) if total else 0)
    fig=go.Figure(go.Scatter(x=datas,y=pcts,mode="lines+markers+text",
        line=dict(color="#1a6fd4",width=3),
        marker=dict(color="#64b4ff",size=10,line=dict(color="#1a6fd4",width=2)),
        text=[f"{p}%" for p in pcts],textposition="top center",
        textfont=dict(color=TEXT,size=12),
        fill="tozeroy",fillcolor="rgba(26,111,212,0.15)",
        hovertemplate="<b>%{x}</b><br>%{y}%<extra></extra>"))
    fig.add_hline(y=70,line_dash="dash",line_color="rgba(255,255,255,0.3)",
                  annotation_text="Meta 70%",annotation_font_color=TEXT)
    fig.update_layout(xaxis=dict(gridcolor=GRID,color=TEXT),
                      yaxis=dict(gridcolor=GRID,color=TEXT,range=[0,105]))
    return _layout(fig, f"Evolução da Conformidade — {norma}", 320, dict(t=50,b=30,l=50,r=20))

def chart_comparativo(aud1, aud2, gs1, gs2):
    nomes,p1,p2=[],[],[]
    for g,s in gs1.items():
        nomes.append(g.split(" - ")[0])
        a1=sum(s.values())-s.get("Não Aplica",0)
        s2=gs2.get(g,{}); a2=sum(s2.values())-s2.get("Não Aplica",0)
        p1.append(round(s.get("Conforme",0)/a1*100,1) if a1 else 0)
        p2.append(round(s2.get("Conforme",0)/a2*100,1) if a2 else 0)
    fig=go.Figure()
    fig.add_trace(go.Bar(name=aud1["data_auditoria"],x=nomes,y=p1,marker_color="#1a6fd4",opacity=0.9))
    fig.add_trace(go.Bar(name=aud2["data_auditoria"],x=nomes,y=p2,marker_color="#06b6d4",opacity=0.9))
    fig.update_layout(barmode="group",
        xaxis=dict(gridcolor=GRID,color=TEXT),
        yaxis=dict(gridcolor=GRID,color=TEXT,range=[0,105],title="% Conformidade"))
    return _layout(fig,"Comparativo entre Auditorias",380,dict(t=50,b=90,l=50,r=10))