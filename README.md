# Dashboard Automatizado para Facebook Ads

Este projeto fornece um dashboard em Streamlit para acompanhar campanhas de conversão e mensagens (Direct e WhatsApp) do Facebook Ads. O fluxo principal executa a coleta automática de métricas via Marketing API, normaliza os dados e apresenta indicadores essenciais.

## Funcionalidades

- Resumo com investimento, conversas iniciadas, conversões e custo por conversa.
- Tabela comparativa por campanha com métricas de eficiência (CPM, CPC, CTR, custo por conversa e custo por conversão).
- Séries históricas diárias para investimento, conversas, conversões e cliques.
- Configuração por variáveis de ambiente e filtros de período direto na interface.

## Como executar

1. Crie um ambiente virtual e instale as dependências:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Defina as variáveis de ambiente necessárias:

   ```bash
   export FACEBOOK_ACCESS_TOKEN="seu_token"
   export FACEBOOK_ACCOUNT_ID="123456789"
   export FACEBOOK_API_VERSION="v18.0"  # opcional
   ```

3. Execute o Streamlit:

   ```bash
   streamlit run facebook_dashboard/app.py
   ```

4. Acesse o dashboard no navegador (por padrão em <http://localhost:8501>).

## Estrutura de pastas

- `facebook_dashboard/config.py`: leitura de configurações via variáveis de ambiente.
- `facebook_dashboard/facebook_client.py`: cliente simples para o endpoint de insights.
- `facebook_dashboard/data_processing.py`: normalização, agregações e formatação de métricas.
- `facebook_dashboard/app.py`: interface Streamlit do dashboard.
- `facebook_dashboard/tests/`: testes unitários para as funções de processamento de dados.

## Testes

Execute os testes com pytest:

```bash
pytest
```
