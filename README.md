# Radar MOBA Cloud V1

Base inicial do Radar MOBA: coleta agendada, PostgreSQL no Supabase e análise de tendências para Dota 2, Deadlock e League of Legends.

## Estado desta entrega

Esta é a **Etapa 1 (fundação)**. Ela inclui:
- estrutura inicial do repositório;
- esquema SQL inicial para o Supabase;
- configuração dos três jogos;
- workflow de validação no GitHub Actions;
- workflow agendado de 12 em 12 horas, inicialmente em modo *dry run* (não coleta dados ainda);
- documentação de configuração e segurança.

Ainda não inclui integrações reais com YouTube, Twitch, Kick, Steam ou Gemini. Elas entram nas próximas etapas, após validar a conexão e o banco.

## 1. Criar o repositório

1. No GitHub, crie um repositório chamado `radar-moba`.
2. Marque-o como **Public**, conforme a decisão do projeto.
3. Não inicialize com README, `.gitignore` ou licença, pois estes arquivos já estão neste pacote.
4. Baixe e extraia este ZIP.
5. Envie o conteúdo da pasta para o repositório (os arquivos devem ficar na raiz, não dentro de outra pasta `radar-moba-cloud-v1`).

## 2. Preparar o Supabase

1. Abra o projeto existente no Supabase.
2. Entre em **SQL Editor** > **New query**.
3. Abra `database/schema.sql`, copie todo o conteúdo e execute.
4. Em **Project Settings** > **API**, localize:
   - Project URL;
   - `service_role` key (secret).
5. Não publique nem compartilhe a `service_role` key. Ela deve existir somente nos GitHub Actions Secrets.

O esquema habilita RLS nas tabelas. A leitura do dashboard será restrita a usuários autenticados. Para esta primeira versão, a política permite leitura a qualquer usuário autenticado do projeto Supabase. Para manter o painel efetivamente privado, desative o cadastro público em **Authentication > Settings** e mantenha apenas sua conta autorizada. Não use a chave `service_role` no navegador.

## 3. Configurar GitHub Actions Secrets

No repositório GitHub:
**Settings** > **Secrets and variables** > **Actions** > **New repository secret**.

Crie estes secrets:

| Nome | Valor |
|---|---|
| `SUPABASE_URL` | Project URL do Supabase |
| `SUPABASE_SERVICE_ROLE_KEY` | Chave `service_role` do projeto |

Não crie um arquivo `.env` com credenciais e não coloque chaves em `config/`, no README ou no código.

## 4. Executar a validação

Depois de enviar os arquivos:
1. Abra a aba **Actions** no GitHub.
2. Se necessário, habilite workflows para o repositório.
3. Execute **Radar MOBA - Validate** > **Run workflow**.
4. Confirme que o job terminou com um check verde.

O workflow de coleta agendada roda às 00:00 e 12:00 UTC (21:00 e 09:00 no horário de Brasília, UTC-3). Por enquanto, ele apenas valida a configuração e registra que a coleta real ainda será implementada.

## 5. Segurança e privacidade

- O repositório é público: nunca adicione tokens, senhas, chaves de API ou dados privados.
- O dashboard será privado. GitHub Pages não será usado para publicar dados privados.
- A aplicação web futura deverá autenticar via Supabase Auth e consultar somente dados permitidos por RLS.
- A `service_role` key será usada somente nos workflows de backend; ela ignora RLS e nunca pode ir para o frontend.
- Desative o cadastro público do Supabase Auth para evitar que terceiros criem contas no projeto.
- Não habilite `pull_request_target` para executar código de contribuições externas com acesso aos secrets.
- O workflow agendado usa o branch padrão e pode atrasar alguns minutos em períodos de alta demanda.

## 6. Estrutura

```text
.github/workflows/
  validate.yml
  collect.yml
config/
  games.json
database/
  schema.sql
src/radar_moba/
  __init__.py
  settings.py
tests/
  test_config.py
requirements.txt
```

## Próxima etapa

Após validar o workflow e o banco, a Etapa 2 será implementar os primeiros coletores, começando pelo YouTube Data API, com armazenamento de snapshots e deduplicação.
