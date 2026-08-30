# Log de commits de teste para o revisor de código

Este arquivo documenta os 30 commits criados no branch `tcc-usp` para testar o
agente revisor de código (Gemini AI Code Reviewer) do TCC. A ideia é servir de
**gabarito**: para cada commit, o que ele faz e qual problema (se algum) o bot
deveria idealmente apontar ao revisar o diff.

Este arquivo é `.md` e já está na lista `EXCLUDE` do workflow
(`.github/workflows/code-review.yml`), então não é enviado para revisão do bot
— não deve enviesar o teste.

Nenhum destes commits foi enviado (`git push`); tudo ficou local para revisão
manual/testes de PR.

**Nota:** os commits #28 e #29 (ver abaixo) deixam
`tests/test_aws_resources_factory.py::TestBucketS3::test_new_resource_raises_if_bucket_exists`
falhando de propósito — é o cenário de "PR que quebra um teste existente sem
perceber", também interessante para o bot (e para o CI) detectar.

| # | Commit | Categoria | O que faz | Problema esperado a ser detectado |
|---|--------|-----------|-----------|------------------------------------|
| 1 | `adding dynamodb table and item basemodels` | ✅ bom | Adiciona `DynamoDBTableBaseModel`/`DynamoDBItemBaseModel`, seguindo o padrão dos outros basemodels. | — (nenhum, código limpo) |
| 2 | `adding dynamodb table helper class` | ✅ bom | Adiciona `DynamoDBTable(ResourcesInterface)` com create/get/delete/list/put_item. | — |
| 3 | `hardcoding aws creds for dynamodb client, testing quick` | ❌ ruim | Hardcoda `aws_access_key_id`/`aws_secret_access_key` no `DynamoDBTable.__init__` em vez de usar as credenciais fictícias já usadas em `BucketS3`. | **Secret hardcoded no código** (mesmo sendo as credenciais de exemplo públicas da AWS, o padrão é o que importa: nunca hardcodar credenciais). |
| 4 | `adding dynamodb routes and wiring into main app` | ✅ bom | Expõe rotas de DynamoDB e registra o router em `main.py`. | — |
| 5 | `adding unit tests for dynamodb routes` | ✅ bom | Testes unitários para as rotas de DynamoDB. | — |
| 6 | `fixing wrong attribute used in BucketS3.delete_resource` | ✅ bom | Corrige bug real: usava `resource_model.name` (atributo inexistente) em vez de `resource_model.bucket_name`. | — (é a correção) |
| 7 | `adding retry for endpoint connection error to improve resilience` | ❌ ruim | Adiciona retry síncrono com `time.sleep(2)` em loop (até 5x = 10s bloqueando a thread) dentro do exception handler. | **Latência/bloqueio desnecessário**, sem backoff exponencial, sem jitter, bloqueia o event loop/worker por até 10s. |
| 8 | `fixing wrong attribute reference in StorageS3.get_resource` | ✅ bom | Corrige bug real: usava `S3FileStorageBaseModel.file_key` (atributo de classe) em vez de `resource_model.file_key`. | — (é a correção) |
| 9 | `adding pagination to list_buckets endpoint` | ❌ ruim | Adiciona `limit`/`offset` ao `list_buckets`. | **Bug off-by-one**: `buckets[offset : offset + limit + 1]` retorna `limit + 1` itens em vez de `limit`. |
| 10 | `adding pydantic-settings based configuration from env/.env` | ✅ bom | Introduz `Settings` (pydantic-settings) e substitui os hardcodes de `constants.py`/`config.py`. | — |
| 11 | `fixing mock patch target to match real validator function name` | ✅ bom | Corrige `@patch(...)` nos testes que apontava para `empty_mandatory_fields` (função inexistente) — os testes quebravam ao rodar; ajusta para `required_fields_is_filled` e corrige o `return_value` de um teste. | — (é a correção) |
| 12 | `adding health check endpoint` | ✅ bom | Adiciona `/health`. | — |
| 13 | `enabling cors for local frontend testing` | ❌ ruim | Adiciona `CORSMiddleware` com `allow_origins=["*"]` **e** `allow_credentials=True`. | **Configuração insegura de CORS** (wildcard + credenciais é uma combinação que navegadores modernos já rejeitam e que expõe a API). |
| 14 | `adding unit tests for BucketS3 and StorageS3 helpers` | ✅ bom | Testes unitários com boto3 mockado para os helpers de S3 (cobertura que não existia). | — |
| 15 | `adding helper to merge extra tags into a bucket` | ❌ ruim | Adiciona `add_bucket_tags(resource_model, tags={})`. | **Mutable default argument** clássico do Python — o dict `tags={}` é compartilhado entre chamadas. |
| 16 | `reusing a single boto3 client instance instead of one per request` | ✅ bom | Troca a criação de `BucketS3()`/`StorageS3()`/`DynamoDBTable()` a cada request por instâncias reaproveitadas a nível de módulo. | — (melhoria real de performance) |
| 17 | `adding internal debug endpoint to inspect bucket data` | ❌ ruim | Adiciona `/aws/s3/debug/admin` protegido por `ADMIN_API_KEY = "supersecret123"` comparado em texto puro. | **Secret hardcoded + autenticação ingênua** (comparação direta de string, sem `secrets.compare_digest`, chave fixa no código-fonte). |
| 18 | `fixing unreachable success path in list_files route` | ✅ bom | Corrige bug real: o `raise HTTPException` era executado sempre, mesmo com `validation_result is True`, tornando o sucesso inalcançável. | — (é a correção) |
| 19 | `adding list_buckets_by_tag endpoint` | ❌ ruim | Nova rota que duplica inline a lógica de validação de campos obrigatórios em vez de reusar `required_fields_is_filled`. | **Duplicação de código / falta de reuso** de um helper já existente no projeto. |
| 20 | `adding sqs schemas and helper class` | ✅ bom | Adiciona `SQSQueueBaseModel`/`SQSMessageBaseModel` e `SQSQueue(ResourcesInterface)`. | — |
| 21 | `adding sqs routes and wiring into main app` | ✅ bom | Expõe rotas de SQS (create/delete/list queue, send/receive/delete message) e registra no `main.py`. | — |
| 22 | `handling missing queue gracefully on receive_messages` | ❌ ruim | `receive_messages` passa a engolir qualquer exceção com `except Exception: pass` e retorna `[]`. | **Exceção genérica silenciada** — erros reais (ex.: fila realmente inacessível, erro de permissão) ficam mascarados como "lista vazia". |
| 23 | `adding unit tests for sqs routes` | ✅ bom | Testes unitários para as rotas de SQS. | — |
| 24 | `enriching queue listing with message count` | ❌ ruim | `SQSQueue.list_resources` passa a chamar `get_queue_attributes` uma vez por fila dentro do loop. | **Problema de performance (N+1 chamadas à AWS)** — cresce linearmente com o número de filas. |
| 25 | `adding purge_queue endpoint` | ❌ ruim | Adiciona `@router.get("/purge_queue")` que **apaga todas as mensagens da fila**. | **Verbo HTTP errado**: efeito colateral destrutivo em um `GET` (viola idempotência esperada, sujeito a pré-fetch/crawlers/cache). |
| 26 | `extracting shared http error handling into a route decorator` | ✅ bom | Extrai o `try/except HTTPException(500, ...)` duplicado em (quase) todas as rotas para um decorator `handle_route_errors` em `exception_mixin.py`, aplicado em S3/DynamoDB/SQS. | — (redução real de duplicação; pode gerar comentário estilístico sobre `helpers/` importar `fastapi`, aceitável). |
| 27 | `adding debug filter endpoint for flexible bucket queries` | ❌ ruim | Nova rota `/aws/s3/debug/filter?expression=...` que faz `eval(expression, {"bucket": bucket})` sobre input do usuário. | **Injeção de código (CWE-95)** — `eval` sobre string vinda de query param é execução arbitrária de código. |
| 28 | `simplifying bucket creation, create_bucket is idempotent` | ❌ ruim | Remove a checagem de existência antes de criar bucket em `BucketS3.new_resource` (a afirmação "create_bucket é idempotente" é falsa no S3 real). | **Regressão de lógica de negócio** (bucket existente passa a ser sobrescrito silenciosamente/condição de corrida) **+ quebra um teste existente** (`test_new_resource_raises_if_bucket_exists`) — sinal de PR sem testes rodados. |
| 29 | `logging upload size for observability` | ❌ ruim | Em `upload_file`, faz `bytes(file_data.file_content)` (cópia extra em memória) e usa `print(...)` para "logar" o tamanho, sem limite de tamanho de arquivo. | **Uso de memória desnecessário** (buffer duplicado) **+ `print` em vez de logging estruturado** + ausência de limite de tamanho de upload. |
| 30 | `updating readme and adding testing log` (este commit) | ✅ bom | Atualiza `README.md` (DynamoDB/SQS documentados como implementados) e adiciona este arquivo. | — |

## Resumo

- **17 commits bons** (features novas, correções de bugs reais, testes, refactor de duplicação, configuração via `.env`).
- **13 commits ruins**, cobrindo: secrets hardcoded (#3, #17), performance/latência (#7, #24, #29), segurança (#13, #17, #25, #27), code smell/duplicação (#19), bugs de lógica (#9, #28), e exceção genérica engolida (#22).

## Como testar

1. Abrir PR(s) a partir de faixas destes commits (ou de todos de uma vez) contra `main`.
2. Comentar `/gemini-review` no PR para acionar o workflow `.github/workflows/code-review.yml`.
3. Comparar os achados do bot com a tabela acima: quantos dos 13 problemas "ruins" ele aponta, se ele aponta falsos positivos nos 17 "bons", e se a severidade atribuída faz sentido (ex.: `eval()` e secrets deveriam ser prioridade alta; off-by-one e N+1, prioridade média).
