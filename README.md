# Projeto 90 Dias — API Back-end

Projeto desenvolvido durante uma jornada prática de estudos para desenvolver habilidades como desenvolvedor back-end.

A aplicação utiliza Python e FastAPI para disponibilizar uma API REST de gerenciamento de itens e integração com provedores de inteligência artificial, aplicando conceitos de arquitetura em camadas, persistência de dados, tratamento de erros, logs, testes automatizados e integração com serviços AWS.

## Tecnologias utilizadas

- Python
- FastAPI
- Pydantic
- Pydantic Settings
- SQLite
- Boto3
- Google Gen AI SDK
- AWS S3
- AWS Systems Manager Parameter Store
- AWS Lambda
- AWS CloudWatch
- AWS Bedrock
- Pytest
- Moto
- Git e GitHub
- GitHub Actions

## Arquitetura

A aplicação utiliza arquitetura em três camadas:

- **Controller:** recebe e organiza as requisições HTTP.
- **Service:** concentra as regras de negócio e validações.
- **Repository:** responsável pelo acesso aos dados e pela comunicação com serviços externos.

### Fluxo principal

```mermaid
flowchart TD
    A[Cliente] --> B[FastAPI]
    B --> C[Controller]
    C --> D[Service]

    D --> E[Item Repository]
    E --> F[(SQLite)]
    E --> G[Repositório em memória]

    D --> H[LLM Service]
    H --> I[LLM Provider]
    I --> J[Gemini Provider]
    I --> K[Bedrock Provider]

    J --> L[Google Gemini API]
    K --> M[Amazon Bedrock]
```

### Integração com LLM

A aplicação possui uma estrutura genérica para integração com modelos de linguagem (LLMs).

Foi definido um contrato comum chamado `LLMProvider`, que padroniza a comunicação com diferentes provedores.

Atualmente, existem duas implementações:

- **GeminiProvider:** integração com a API do Google Gemini.
- **BedrockProvider:** integração com o Amazon Bedrock.

A seleção do provedor é feita por meio da variável de ambiente `LLM_PROVIDER`.

Essa estrutura permite adicionar novos provedores futuramente sem precisar modificar as regras de negócio do `LLMService`.

As respostas dos provedores seguem um formato padronizado, contendo:

- Texto gerado.
- Tokens de entrada.
- Tokens de saída.
- Total de tokens utilizados.

## Funcionalidades implementadas

- Listagem de itens.
- Cadastro de itens.
- Persistência com SQLite.
- Repositório em memória para testes e desenvolvimento.
- Seleção do repositório por variável de ambiente.
- Arquitetura em três camadas.
- Integração com provedores de LLM.
- Seleção do provedor de IA por variável de ambiente.
- Retorno padronizado de respostas e consumo de tokens.
- Tratamento global de exceções.
- Respostas de erro padronizadas.
- Identificação de requisições com Request ID.
- Logs estruturados em JSON.
- Mascaramento de CPF nos logs.
- Testes automatizados.
- Integração contínua com GitHub Actions.

## Endpoints de inteligência artificial

### Gerar resposta

`POST /ia/gerar-resposta`

Recebe um prompt e retorna uma resposta gerada pelo provedor de IA, juntamente com o consumo de tokens.

Exemplo de requisição:

```json
{
  "prompt": "Explique o que é Python.",
  "max_tokens": 500,
  "temperature": 1
}
```

### Conversar com histórico

`POST /ia/conversar`

Recebe uma lista de mensagens e envia o histórico ao provedor de IA, permitindo manter o contexto da conversa entre chamadas.

Exemplo de requisição:

```json
{
  "messages": [
    {
      "role": "user",
      "content": "Estou estudando Python."
    },
    {
      "role": "model",
      "content": "Que legal!"
    },
    {
      "role": "user",
      "content": "O que estou estudando?"
    }
  ],
  "max_tokens": 500,
  "temperature": 0.5
}
```

### Gerar JSON estruturado

`POST /ia/gerar-json`

Recebe um prompt e solicita uma resposta estruturada em JSON.

A resposta é interpretada e validada utilizando Pydantic antes de ser devolvida pela API.

Exemplo de resposta:

```json
{
  "analise": {
    "nome": "Caio",
    "linguagem": "Python",
    "nivel": "Intermediario"
  },
  "input_tokens": 50,
  "output_tokens": 22,
  "total_tokens": 72
}
```

Os valores de tokens são ilustrativos e podem variar conforme a solicitação.

## Integrações AWS

Foram desenvolvidas integrações utilizando Boto3:

- **Amazon S3:** envio, download e geração de URLs pré-assinadas para arquivos.
- **AWS Systems Manager Parameter Store:** leitura de parâmetros seguros `SecureString`.
- **AWS Lambda:** função independente de health check.
- **Amazon CloudWatch:** estrutura básica de monitoramento dos logs da Lambda.
- **Amazon Bedrock:** integração para geração de respostas com modelos de inteligência artificial e retorno do consumo de tokens.

As integrações AWS foram testadas localmente com mocks e Moto, sem depender de chamadas reais à AWS.

A publicação e validação nos serviços AWS permanecem pendentes devido à indisponibilidade de acesso à conta.

Os testes automatizados dos provedores LLM utilizam mocks para validar o comportamento sem depender de chamadas externas.

Além dos testes automatizados, foram realizadas chamadas reais à API do Google Gemini para validar:

- Geração de respostas e contagem de tokens.
- Comparação de respostas com diferentes valores de temperatura.
- Conversação com histórico de mensagens.
- Geração de JSON estruturado e validação com Pydantic.
- Estimativa de consumo e custo baseada nos tokens medidos.

## Configuração do ambiente

1. Instale Python e uv.
2. Clone o repositório.
3. Instale as dependências:

```bash
uv sync
```

4. Crie seu arquivo `.env` com base no `.env.example`.
5. Configure o provedor desejado.

### Utilizando Gemini

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=sua_chave
GEMINI_MODEL=gemini-3.5-flash-lite
```

### Utilizando Bedrock

```env
LLM_PROVIDER=bedrock
BEDROCK_MODEL_ID=seu_model_id
AWS_REGION=us-east-2
```

Para utilizar o Bedrock, também é necessário configurar as credenciais AWS e as permissões apropriadas.

**Importante:** nunca compartilhe ou envie seu arquivo `.env` para o GitHub.

## Executando a aplicação

```bash
uv run uvicorn app.main:app --reload
```

A documentação interativa da API estará disponível em:

http://127.0.0.1:8000/docs

## Testes

Os testes automatizados são executados com:

```bash
uv run pytest -v
```

Os testes cobrem regras de negócio, endpoints, repositórios, providers, dependências, tratamento de erros e integrações simuladas.

## Aprendizados

Este projeto foi desenvolvido para praticar organização de código, separação de responsabilidades, integração com serviços externos, arquitetura desacoplada, testes automatizados, tratamento de falhas, logs, inteligência artificial e versionamento com Git.

```

```
