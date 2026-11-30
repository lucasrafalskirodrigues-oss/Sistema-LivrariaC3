# Sistema de Livraria — versão MongoDB (C3)

Projeto da disciplina **Banco de Dados** (FAESA, 2026/2 — Prof. Howard Roatti).
Continuação do projeto C2 (Python + Oracle): a aplicação de console agora usa o **MongoDB**
para todas as operações. O Oracle só é usado **uma vez**, pelo script de migração
`src/createCollectionsAndData.py`, para trazer os dados da versão anterior.

## Vídeo demonstrativo

link: https://youtu.be/TiiZerDVpFo

## Integrantes

* Lucas Rafalski Rodrigues
* Otávio Lopes de Souza Rafalski

## Tecnologias

* Python 3.12 (Linux)
* **PyMongo** — apenas como driver de conexão/execução. Sem ORM/ODM: inserções, consultas, atualizações,
  exclusões, `$lookup` e `$group` são escritos diretamente na sintaxe nativa do MongoDB.
* **oracledb** — somente para a migração (`createCollectionsAndData.py`).

## Modelo de dados

Diagrama relacional: `docs/Diagrama_Livraria_MongoDB.png` (e `.pdf`). Os diagramas da versão C2 foram mantidos em `docs/`.

| Coleção | Campos |
|---|---|
| `autores` | `id_autor` (único), `nome` (obrigatório), `nacionalidade` |
| `livros` | `id_livro` (único), `titulo`, `genero`, `preco` (> 0), `estoque` (>= 0), `id_autor` → autores |
| `pedidos` | `id_pedido` (único), `id_livro` → livros, `cliente`, `quantidade` (> 0), `data_pedido` (Date) |

`autores` 1—N `livros` 1—N `pedidos`. As referências são os próprios `id_*` (sem documentos embutidos);
a integridade referencial é garantida pela aplicação. Além disso, o script de criação define no banco:
índices únicos em `id_autor`, `id_livro`, `id_pedido` e validação de esquema (`$jsonSchema`) com campos
obrigatórios, `preco > 0`, `estoque >= 0` e `quantidade > 0`.

## Estrutura

```
docs/        diagramas (Diagrama_Livraria_MongoDB.png/.pdf) e gerar_diagrama.py
scripts/     SQL do Oracle (C2), dados_exemplo.json, relatorios_oracle_c2/ (SQL antigo, só referência)
tests/       test_integracao.py (testes contra um MongoDB real)
src/
  conexion/    mongo_queries.py (MongoDB), oracle_queries.py (Oracle, só migração)
  model/       Autor, Livro, Pedido (construtor, getters/setters, to_string, associações)
  controller/  ControllerAutor, ControllerLivro, ControllerPedido (operações no MongoDB)
  reports/     relatorios.py (pipelines de agregação)
  utils/       config.py (menus), entrada.py, formularios.py, splash_screen.py
  createCollectionsAndData.py   cria as coleções e migra Oracle -> MongoDB
  criar_tabelas_e_dados.py      (C2) cria as tabelas no Oracle; útil só para preparar a origem da migração
  principal.py                  ponto de entrada
```

## Requisitos e instalação (Linux)

```bash
git clone <URL-DO-REPOSITORIO>
cd Sistema-Livraria
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 1. Subir o MongoDB

Se a VM da disciplina já oferece um serviço MongoDB, use-o (confira `~/AMBIENTE.txt` e o `docker-compose.yml`).
Caso contrário, com Docker:

```bash
docker run -d --name mongo-livraria -p 27017:27017 -v mongo_livraria:/data/db mongo:7
docker ps                                   # o contêiner deve aparecer como "Up"
```

Para parar/religar sem perder dados: `docker stop mongo-livraria` / `docker start mongo-livraria`.

### Configuração da conexão (variáveis de ambiente, todas opcionais)

| Variável | Padrão | Uso |
|---|---|---|
| `MONGO_HOST` / `MONGO_PORT` | `localhost` / `27017` | endereço do servidor |
| `MONGO_DB` | `labdatabase` | nome do banco |
| `MONGO_USER` / `MONGO_PASSWORD` | (sem autenticação) | credenciais, se o servidor exigir |
| `MONGO_AUTH_SOURCE` | padrão do MongoDB (`admin`) | banco de autenticação |
| `MONGO_URI` | — | URI completa (tem prioridade sobre as demais) |

Alternativa às variáveis: criar `src/conexion/passphrase/authentication.mongo` com `usuario,senha`
(mesmo formato do projeto do professor; a pasta é ignorada pelo Git). Nenhuma credencial fica no código.

```bash
export MONGO_USER="usuario"       # somente se o seu MongoDB exigir autenticação
export MONGO_PASSWORD="senha"
```

## 2. Criar as coleções e migrar do Oracle

```bash
cd src
python3 createCollectionsAndData.py
```

O script lê `autores`, `livros` e `pedidos` no Oracle, cria as coleções no MongoDB e grava os documentos
(IDs e relacionamentos preservados), mostrando quantos registros foram lidos, inseridos e já existentes.

| Comando | O que faz |
|---|---|
| `python3 createCollectionsAndData.py` | **Preserva** os dados existentes; só insere o que ainda não existe (rodar de novo não duplica nem sobrescreve) |
| `python3 createCollectionsAndData.py --recriar` | **Apaga e recria** as coleções (pede que você digite `SIM`); depois migra |
| `python3 createCollectionsAndData.py --recriar --sim` | idem, sem pedir confirmação |
| `python3 createCollectionsAndData.py --sem-oracle` | só cria coleções e índices, sem migrar |
| `python3 createCollectionsAndData.py --dados-exemplo` | carrega `scripts/dados_exemplo.json` (os mesmos dados de exemplo do C2). **Não é migração**; serve para testar sem Oracle |

O Oracle é lido **antes** de qualquer alteração no MongoDB: se a leitura falhar, o script informa
`MIGRAÇÃO NÃO REALIZADA`, retorna código de saída 2 e não apaga nada.

### Configuração do Oracle (somente para a migração)

Valores padrão: host `localhost`, porta `1521`, service `XEPDB1`.

```bash
export ORACLE_USER="system"
export ORACLE_PASSWORD="oracle"
# opcionais: ORACLE_HOST, ORACLE_PORT, ORACLE_SERVICE, ORACLE_SID, ORACLE_THICK=1
```

Se o Oracle da VM estiver em contêiner: `cd ~/database_services && docker compose up -d oracle`
e aguarde ficar "healthy". As tabelas do C2 precisam existir e conter os dados. Se ainda não existirem,
crie-as com `python3 criar_tabelas_e_dados.py --dados` (ainda dentro de `src/`).

## 3. Executar o sistema

```bash
cd src
python3 principal.py
```

* **Splash screen:** nome do sistema, integrantes, disciplina/semestre/professor e a contagem de documentos
  de cada coleção (`count_documents`).
* **1 – Relatórios:** (1) Vendas por Gênero — `$lookup` + `$group` + `$sum`; (2) Vendas por Autor —
  `$lookup` duplo + `$group`; (3) Pedidos Detalhados — `$lookup` com autores e livros. Os pipelines estão
  em `src/reports/relatorios.py`; todo o cálculo roda dentro do MongoDB.
* **2 – Inserir:** escolha a entidade, informe os campos (o ID é gerado automaticamente), veja o documento
  gravado e decida se continua. Bloqueia: campo obrigatório vazio, preço ≤ 0, estoque negativo,
  quantidade ≤ 0, autor/livro inexistente e duplicidades (autor com o mesmo nome; mesmo título para o mesmo autor).
  Em pedidos, ENTER na data usa a data de hoje (formato `DD/MM/AAAA`).
* **3 – Remover:** lista os documentos, pede o ID e a confirmação. Se houver dependentes (livros de um autor;
  pedidos de um livro), avisa e pergunta se deseja removê-los também (filhos primeiro, depois o pai);
  se responder não, a remoção é cancelada.
* **4 – Atualizar:** lista, pede o ID e mostra cada campo com o valor atual entre colchetes (**ENTER mantém**);
  valida tudo de novo e exibe o documento atualizado.
* **0 – Sair:** encerra o programa.

## Testes

Com o MongoDB no ar (usa o banco `livraria_teste`, que é **apagado** no início; nunca o banco real):

```bash
python3 -m unittest discover -s tests -v
```

Cobrem: conexão, criação das 3 coleções, índices únicos e validador, migração idempotente, inserções,
bloqueio de cadastros inválidos, atualização, exclusão simples e em cascata, e os três relatórios comparados
com valores calculados à mão. O teste da migração usa um *stub* do Oracle (não há Oracle nos testes):
ele valida a conversão de tipos e a gravação, **não** a conexão Oracle real.

## Problemas comuns

* `Connection refused` / `ServerSelectionTimeoutError`: MongoDB fora do ar (`docker ps`) ou host/porta errados.
* `Authentication failed`: confira `MONGO_USER`, `MONGO_PASSWORD` e `MONGO_AUTH_SOURCE`.
* `ERRO ao ler o Oracle` no script de migração: confira `ORACLE_*`, se o Oracle está "healthy" e se as tabelas existem.
* `externally-managed-environment` no `pip`: ative o venv (`source .venv/bin/activate`).
* Cuidado: nunca use `docker compose down -v` (apaga os dados dos bancos).
* Os IDs novos são `máximo atual + 1`; ao apagar o último documento, seu número pode ser reutilizado.

## Vídeo demonstrativo

Link: (inserir aqui o link do vídeo desta versão — o link do C2 era https://youtu.be/N-KymM7jTTY)

## Uso de IA

Veja `PROMPTS.md`.
