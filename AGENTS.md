# AGENTS.md — Instruções para agentes de IA

## 1. Sobre o projeto

Este projeto é uma API back-end desenvolvida em Python e FastAPI como parte de uma jornada prática de estudos.

A aplicação trabalha com gerenciamento de itens, integração com provedores de modelos de linguagem (LLMs), persistência de dados, testes automatizados e conceitos de integração com AWS.

O objetivo é manter um código organizado, testável, seguro e de fácil manutenção.

## 2. Tecnologias

- Python
- FastAPI
- Pydantic
- SQLite
- Boto3
- Google Gen AI SDK
- AWS Bedrock
- Pytest
- Moto
- Git e GitHub

## 3. Arquitetura

O projeto utiliza arquitetura em três camadas:

- **Controllers:** recebem as requisições HTTP, validam entradas por meio dos schemas e retornam respostas.
- **Services:** concentram as regras de negócio e orquestram as operações.
- **Repositories:** cuidam do acesso aos dados e da comunicação com provedores externos.

Respeite a separação de responsabilidades.

Não coloque regras de negócio nos controllers nem acesso direto ao banco de dados nos services.

As integrações com LLM devem respeitar a interface definida em `app/repositories/llm/base.py`.

## 4. Padrões de código

- Utilize Python seguindo PEP 8.
- Prefira nomes claros e descritivos.
- Utilize type hints sempre que possível.
- Utilize Pydantic para validação de dados de entrada e saída.
- Evite duplicação de código.
- Prefira funções e classes com responsabilidades bem definidas.
- Não adicione dependências sem necessidade.
- Não altere a arquitetura existente sem justificar a mudança.

## 5. Tratamento de erros e logs

- Utilize as exceções personalizadas existentes em `app/core/exceptions.py`.
- Respeite os handlers globais de exceção.
- Utilize os mecanismos de logging já existentes.
- Preserve o middleware de Request ID.
- Nunca registre senhas, chaves de API, tokens de autenticação ou dados pessoais sem necessidade.
- Preserve a lógica de mascaramento de CPF.

## 6. Integrações com IA

Os provedores disponíveis são:

- Google Gemini
- Amazon Bedrock

O provedor utilizado é selecionado pela configuração `LLM_PROVIDER`.

Respeite a interface comum dos provedores.

Preserve os recursos existentes:

- Geração de respostas.
- Conversação com histórico de mensagens.
- Geração de JSON estruturado.
- Validação de respostas com Pydantic.
- Contagem de tokens de entrada e saída.

Não presuma que o modelo sempre retorna JSON válido. Mantenha o tratamento de erros e a validação.

## 7. Testes

Antes de finalizar uma alteração:

1. Execute os testes relacionados à funcionalidade modificada.
2. Execute a suíte completa com:

```powershell
uv run pytest -v
```

3. Corrija eventuais falhas antes de considerar a tarefa concluída.

Utilize mocks quando necessário para testar integrações externas sem realizar chamadas reais.

Não faça chamadas pagas a serviços externos.

## 8. Segurança e configurações

- Nunca exponha valores de `.env`.
- Nunca inclua chaves de API ou credenciais no código.
- Utilize `.env.example` para documentar variáveis necessárias, sem valores secretos.
- Não altere configurações reais do ambiente sem autorização.
- Não habilite serviços pagos nem gere custos na AWS ou em provedores de IA.
- Não remova proteções existentes de segurança.

## 9. Comandos úteis

Instalar dependências:

```powershell
uv sync
```

Executar a aplicação:

```powershell
uv run uvicorn app.main:app --reload
```

Executar testes:

```powershell
uv run pytest -v
```

## 10. Regras obrigatórias de autorização e alterações

Estas regras são obrigatórias e têm prioridade sobre qualquer conveniência de implementação.

- Antes de alterar arquivos, entenda como a funcionalidade atual está implementada.
- Prefira alterações pequenas e compatíveis com a arquitetura existente.
- Não remova funcionalidades para simplificar uma implementação.
- Não invente funcionalidades, configurações ou resultados de testes.
- Informe quais arquivos foram criados ou modificados.
- Explique resumidamente o motivo das alterações.
- Não faça commits, pushes ou merges sem autorização explícita.
- Não execute comandos destrutivos sem autorização.
- Quando houver dúvida sobre uma decisão importante, pergunte antes de alterar.

### 10.1 Respeito ao escopo solicitado

- Faça exclusivamente o que o usuário pediu.
- Não crie funcionalidades adicionais por iniciativa própria.
- Não faça refatorações, otimizações, correções ou melhorias fora do escopo autorizado.
- Não altere arquivos que não sejam necessários para a tarefa solicitada.
- Não aproveite uma tarefa para modificar partes não relacionadas do projeto.
- Se identificar melhorias possíveis fora do escopo, apenas informe e aguarde autorização.

### 10.2 Autorização para arquivos

- Nunca crie, edite, exclua, renomeie ou formate arquivos sem autorização dentro do escopo da tarefa.
- Não altere README.md, AGENTS.md, .env, .env.example, arquivos de configuração ou dependências sem autorização específica.
- Nunca modifique ou exclua bancos de dados e arquivos com dados do usuário sem autorização.
- Não sobrescreva arquivos existentes sem necessidade e autorização.

### 10.3 Autorização para comandos

- Não execute comandos de terminal sem autorização explícita do usuário.
- Não execute comandos destrutivos, como exclusão, restauração, limpeza ou sobrescrita de arquivos, sem autorização específica.
- Não instale dependências ou altere ambientes de desenvolvimento sem autorização.
- Quando o usuário autorizar a execução de testes, limite os comandos ao necessário para essa finalidade.
- A autorização para executar um comando específico não representa autorização para executar outros comandos não relacionados.
- Não execute comandos adicionais por conveniência, mesmo que pareçam inofensivos.

### 10.4 Segurança e serviços externos

- Nunca solicite que o usuário compartilhe chaves de API, senhas, tokens ou conteúdo confidencial de arquivos .env.
- Nunca exponha credenciais nas respostas, logs ou arquivos.
- Não envie arquivos ou dados do projeto para serviços externos sem autorização.
- Não faça chamadas pagas ou operações que possam gerar custos sem autorização expressa.
- Não altere configurações de AWS, Gemini ou outros provedores sem autorização.

### 10.5 Git e publicação

- Não faça commits, pushes, merges, rebases ou publicações sem autorização explícita.
- Não descarte alterações existentes do usuário.
- Não execute git reset, git restore, git clean ou comandos equivalentes sem autorização específica.
- Preserve alterações anteriores que não façam parte da tarefa atual.

### 10.6 Conferência obrigatória antes de finalizar

Antes de considerar qualquer tarefa concluída:

1. Informe todos os arquivos criados.
2. Informe todos os arquivos modificados.
3. Justifique por que cada arquivo precisou ser alterado.
4. Informe todos os comandos executados.
5. Apresente os resultados dos testes realmente executados.
6. Informe problemas encontrados e funcionalidades que não foram validadas.
7. Não declare sucesso se não tiver evidências.

### 10.7 Dúvidas e situações não autorizadas

Se uma implementação exigir alguma ação fora do escopo, interrompa essa parte do trabalho e pergunte ao usuário antes de prosseguir.

**Na dúvida, não execute, não altere e não exclua. Pergunte primeiro.**

## 11. Documentação

Mantenha o README.md atualizado quando novas funcionalidades, endpoints ou configurações forem adicionados.

Documente decisões arquiteturais importantes.

Prefira Markdown organizado, com títulos, listas e exemplos de código.

## 12. Objetivo principal

Toda alteração deve contribuir para um projeto organizado, seguro, testável e compreensível, mantendo a arquitetura existente e priorizando a qualidade do código.
