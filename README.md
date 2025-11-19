# Sistema de Monitoria - Comparação de Dados

Sistema automatizado para comparação de publicações entre o Diário Oficial (CSV) e a base de dados do Radar (SQL Server).

##  Descrição

Este projeto realiza a comparação diária entre as publicações do Diário Oficial (formato CSV) e os registros armazenados no banco de dados do Radar. O sistema gera relatórios HTML detalhados com estatísticas e identificação de discrepâncias.

##  Funcionalidades Principais

- **Download automatizado de CSVs** do Diário Oficial Aberto
- **Comparação de dados** entre CSV e base SQL Server
- **Identificação de documentos faltantes** na base
- **Geração de relatórios HTML** com dashboard interativo
- **Monitoramento de múltiplos dias** (últimos 5 dias)
- **Validação de importações** via API

##  Tecnologias Utilizadas

- Python 3.x
- Pyppeteer (automação do navegador)
- Pandas (processamento de dados)
- PyODBC (conexão com SQL Server)
- HTML/CSS (relatórios)

### Pré-requisitos

- Python 3.8+
- Google Chrome instalado
- Acesso ao SQL Server
- Dependências do projeto

### Instalação das Dependências

```bash
pip install pandas pyppeteer pyodbc
