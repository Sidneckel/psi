# PSI-SI — Diagnóstico de Conformidade

Este projeto é um aplicativo Streamlit para realizar auditorias de conformidade com as normas ISO/IEC 27001 + 27002 e ISO/IEC 27701.

## 🚀 O que o sistema faz

- Permite criar novas auditorias para:
  - **ISO/IEC 27001 + 27002** (93 controles agrupados em 4 categorias)
  - **ISO/IEC 27701** (controles de privacidade para controladores e operadores)
- Avalia cada controle com status:
  - `Conforme`
  - `Não Conforme`
  - `Não Aplica`
- Marca não conformidades como **em andamento** quando aplicável
- Exibe dashboards com gráficos de conformidade
- Compara auditorias históricas e mostra evolução
- Gera relatório em PDF com gráficos e informações da auditoria
- Armazena auditorias localmente em `auditorias.json`

## 🧩 Principais funcionalidades

- `🏠 Início`: visão geral do sistema e métricas resumidas
- `📋 Nova Auditoria — 27001`: formulário de avaliação para ISO/IEC 27001 + 27002
- `📋 Nova Auditoria — 27701`: formulário de avaliação para ISO/IEC 27701
- `📊 Dashboard`: análise de conformidade por auditoria
- `📈 Comparativo`: evolução de conformidade e comparação entre auditorias
- `📄 Relatórios`: visualização de relatório e exportação em PDF
- `🗑️ Gerenciar Auditorias`: exclusão de auditorias salvas

## 📁 Estrutura do projeto

- `app.py` — aplicação Streamlit principal
- `data.py` — definição dos controles das normas
- `storage.py` — leitura, gravação e exclusão de auditorias em JSON
- `utils.py` — cálculo de métricas e estatísticas de conformidade
- `charts.py` — geração de gráficos Plotly para a interface
- `pdf_report.py` — geração de relatório em PDF com ReportLab
- `auditorias.json` — banco de dados local de auditorias
- `assets/style.css` — estilos customizados para a interface
- `requirements.txt` — dependências Python

## ⚙️ Requisitos

- Python 3.11+ recomendado
- Dependências listadas em `requirements.txt`

## ▶️ Como executar

1. Crie e ative um ambiente virtual Python:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Instale as dependências:

```bash
pip install -r requirements.txt
```

3. Execute a aplicação:

```bash
streamlit run app.py
```

4. Abra o endereço mostrado no terminal no navegador, normalmente:

```bash
http://localhost:8501
```

## 🧪 Formato de dados

- Auditorias são salvas em `auditorias.json`
- Cada auditoria contém campos como:
  - `id`
  - `norma`
  - `empresa`
  - `auditor`
  - `data_auditoria`
  - `cenario`
  - `respostas`
  - `stats_total`
  - `stats_grupos`

## 📝 Notas adicionais

- O arquivo `auditorias.json` é criado automaticamente quando a primeira auditoria é salva.
- O app foi desenvolvido para uso local e não possui banco de dados externo.

## 💡 Sugestões de uso

- Use a aba `📄 Relatórios` para gerar o PDF de auditorias completas ou parciais.
- Utilize `📈 Comparativo` após registrar duas ou mais auditorias da mesma norma.
- Exclua auditorias antigas em `🗑️ Gerenciar Auditorias` para manter o histórico organizado.

---

Desenvolvido para diagnóstico de conformidade e suporte a auditorias de segurança da informação e privacidade.