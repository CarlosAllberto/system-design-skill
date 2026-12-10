# Jornadas

O mapa de infraestrutura mostra as peças; o fluxo de código mostra os arquivos de uma rota. A jornada mostra o que acontece do ponto de vista de quem usa, etapa por etapa, e liga cada etapa à peça e ao código que a executam. Exemplo: excluir cliente > digitar a confirmação > excluir no banco > voltar para a lista.

Formato em `map-schema.md`, seção Jornadas.

## Quais jornadas mapear

Cubra o app inteiro, não só o que aparece no mapa de infraestrutura. O que o usuário faz todo dia (tarefas, projetos, CRM, financeiro) costuma ser só "app → banco" na infraestrutura e por isso passa despercebido.

1. Liste as áreas do app: pastas de features ou módulos, segmentos de rota e itens do menu. O `sd.py check` usa as pastas (`src/features`, `src/modules`...) ou, sem elas, as rotas do Next.js.
2. Para cada área, mapeie pelo menos a jornada central: criar o item principal e a ação que leva ao resultado (mover no quadro, aprovar, converter, pagar). Marque a jornada com `areas: ["<pasta>"]`; uma jornada pode cobrir várias áreas.
3. Área que não tem jornada própria (landing, perfil, dashboard só de leitura, utilitário) entra em `journey_skip` com o motivo, para o `check` não cobrar.
4. Rode `sd.py check`: a linha "área sem jornada" lista o que falta.

Dentro de cada área, priorize:

1. Dinheiro: assinar, trocar de plano, cancelar, pagar.
2. Entrada: primeiro acesso, login, convite, recuperação de conta.
3. Ações destrutivas: excluir cliente, projeto, conta ou workspace.
4. O fluxo central do produto (o que o usuário faz todo dia) e o que envolve alguém de fora (link público, aprovação de cliente).
5. Qualquer jornada que o usuário citar.

Não pare em 3 a 6 jornadas: o mapa está completo quando o `check` não lista nenhuma área sem jornada.

## Como montar

1. Comece pela ação de quem usa (`user`): o clique, o envio do formulário.
2. Siga o que a tela faz (`ui`): modal, validação no formulário, carregando, toast, redirecionamento.
3. Entre no backend (`system`) e em terceiros (`external`) só no nível que o usuário perceberia: "grava a tarefa", "cobra no Stripe". O detalhe fica no fluxo de código: ligue com `flow` e `flow_step`.
4. Ramifique com `edges` e `label` curto onde o caminho muda: "confirmou", "cancelou", "sem permissão", "falhou", "link vencido". Use `decision` para a verificação que divide o caminho.
5. Termine em `end` (onde a pessoa fica no fim) em cada ramo.
6. Leia o código para cada etapa: o que a tela realmente faz e o que acontece no erro. Não invente etapas; o que deveria existir e não existe vira recomendação.

## Recomendações

Pense como quem revisa a experiência de um banco. Avalie cada item e recomende só o que resolve um problema real desta jornada:

- **Confirmação** em ação destrutiva ou cara, proporcional ao estrago (digitar o nome para apagar algo grande).
- **Aviso do que muda**: o que será apagado junto, quanto será cobrado, quem será avisado.
- **Desfazer** ou lixeira quando a ação não tem volta.
- **Caminho de erro**: mensagem que diz o que fazer, sem perder o que foi digitado; o que acontece quando o terceiro falha.
- **Estado de espera**: carregando, botão travado contra clique duplo, retorno do pagamento ainda pendente.
- **Permissão**: quem não pode fazer a ação não vê o botão, em vez de ver um erro no fim.
- **Fim claro**: para onde a pessoa vai e o que ela vê (confirmação, próximo passo).
- **Avisos a terceiros**: e-mail ou notificação para quem é afetado.

Formato: etapa nova em `recommendations.steps` (com `why`, `priority`, `effort`), ligada por `recommendations.edges`, com as conexões que saem em `remove_edges`; mudança numa etapa existente em `recommendations.changes` (com `summary` dizendo como deve ficar). Prioridade: `alta` para perda de dados, cobrança errada ou falha de segurança; `media` para erro sem saída ou confusão frequente; `baixa` para acabamento.
