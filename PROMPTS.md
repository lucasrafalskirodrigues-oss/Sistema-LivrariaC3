# PROMPTS.md - Uso de IA no projeto

Conforme o edital, todo prompt usado com ferramentas de IA deve ser registrado aqui.

| # | Data | Ferramenta | Prompt | O que o grupo fez com a resposta |
|---|------|-----------|--------|----------------------------------|
| 1 | 27/10/2026 | Claude (Anthropic) | Enviado o edital do projeto e o tema "Sistema de Gerenciamento de Livraria"; pedido de ajuda para montar o projeto. | Base do projeto (modelo, scripts SQL, classes, menus e relatórios) gerada pela IA; o grupo revisou, testou no Oracle e adaptou. |
| 2 | 27/10/2026 | Claude (Anthropic) | Enviado o repositório de exemplo do professor; pedido para adaptar o projeto ao ambiente da VM. | Ajuste do módulo de conexão (SID/service, modo thick), script Python de criação das tabelas e atualização do README. |
| 3 | 27/10/2026 | Claude (Anthropic) | Enviado o conteúdo do ~/AMBIENTE.txt da VM; pedido para ajustar o projeto às credenciais do Oracle 21c. | Atualização do README com usuário/senha/service corretos e passo a passo para subir o Oracle via Docker. |
| 4 | 28/10/2026 | Claude (Anthropic) | Ajuda para instalar e configurar a VM do professor no VirtualBox (importação do .ova, erro de disco, RAM/CPU, rede NAT e teclado). | Seguimos as instruções para importar e ligar a VM.|
| 5 | 28/10/2026 | Claude (Anthropic) | Passo a passo de Git/GitHub: criar repositório, adicionar colaboradores, gerar token, clonar na VM e mover o projeto para a raiz. | Executamos os comandos e subimos o projeto. |
| 6 | 28/10/2026 | Claude (Anthropic) | Correção de erros no README (escapes de underscore), troca da URL do repositório e dos nomes do grupo. | Aplicamos as correções com sed e pelo GitHub. |
| 7 | 28/10/2026 | Claude (Anthropic) | Geração do diagrama relacional em PNG, porque o Mermaid saiu cortado. | Usamos a imagem gerada pela IA em docs/diagrama.png. |
| 8 | 28/10/2026 | Claude (Anthropic) | Orientação sobre como o grupo faz commits e como o integrante sem VM contribui pelo GitHub. | Dividimos as tarefas entre os três. |
| 9 | 29/10/2026 | Claude (Anthropic) | Revisão final antes da entrega: checklist de pendências, README e PROMPTS.md. | Conferimos os itens do edital. |
| 10 | 28/11/2026 | Claude (Anthropic) | Enviados o ZIP do projeto C2 (Oracle), o edital C3 (MongoDB) e o exemplo do professor; pedida a migração do Sistema de Livraria para MongoDB (PyMongo, sem ODM), script de criação/migração, relatórios com $group/$lookup, diagrama e README. | Código gerado pela IA (conexão Mongo, controllers, relatórios, createCollectionsAndData.py, testes); o grupo deve revisar, testar com o Oracle real e gravar o vídeo. |
