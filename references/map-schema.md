# Schema do map.json

```json
{
  "project": {
    "name": "Meu App",
    "description": "O que o sistema faz em uma frase.",
    "hosting": { "provedor": "VPS Hetzner CX22", "recursos": "2 vCPU, 4 GB de RAM, 40 GB de SSD", "região": "Nuremberg" },
    "logos": true
  },
  "version": 1,
  "nodes": [
    {
      "id": "web",
      "label": "Frontend",
      "type": "frontend",
      "tech": "Next.js 15",
      "logo": "nextdotjs",
      "description": "Interface do usuário e SSR.",
      "host": "VPS"
    }
  ],
  "edges": [
    { "from": "web", "to": "api", "label": "HTTPS/JSON" }
  ],
  "limits": [
    {
      "id": "api-ram",
      "node": "api",
      "scope": "hosting",
      "severity": "warn",
      "label": "Memória",
      "value": "4 GB compartilhados com o Postgres",
      "note": "Node e Postgres na mesma máquina."
    }
  ],
  "recommendations": {
    "nodes": [
      {
        "id": "lb",
        "label": "Load balancer",
        "type": "loadbalancer",
        "tech": "Nginx / HAProxy",
        "logo": "nginx",
        "why": "Remove o ponto único de falha da API e permite escalar na horizontal.",
        "priority": "alta",
        "effort": "médio",
        "cost": "baixo",
        "resolves": ["api-ram"],
        "improves": ["api"]
      }
    ],
    "edges": [ { "from": "web", "to": "lb", "label": "HTTPS" }, { "from": "lb", "to": "api" } ],
    "remove_edges": [ { "from": "web", "to": "api" } ]
  }
}
```

## Campos

**node**: `id` (a-z, 0-9, `-`, `_`), `label`, `type`, `tech`, `description`, `host` (onde roda) e `logo` (opcional). Tipos: `client`, `frontend`, `api`, `service`, `database`, `cache`, `queue`, `storage`, `auth`, `external`, `loadbalancer`, `worker`, `ai`, `monitoring`, `cdn`, `gateway`.

**logo**: slug do [Simple Icons](https://simpleicons.org) (só `a-z` e `0-9`, ex.: `supabase`, `postgresql`, `stripe`, `vercel`, `googledrive`, `redis`), ou uma URL `https://` de imagem. Qualquer outro valor (`javascript:`, `data:`, `http:`) é rejeitado pelo `validate`. Use `false` para forçar o ícone do tipo. Sem o campo, a página tenta adivinhar o logo pelo `label` e pela `tech`.

**project.logos**: `true` por padrão. Com `false`, a página não faz nenhuma requisição ao Simple Icons, ignora também as URLs `https` de `logo` e usa o ícone do tipo em todos os nós.

**edge**: `from`, `to` (ids de nós) e `label` opcional (protocolo ou o que trafega).

**limit**:
- `id` único, `node` (o nó afetado), `label`, `value` e `note` opcional.
- `scope`: `hosting` = limite da hospedagem; `service` = limite de um serviço gerenciado ou de terceiro; `app` = limite do próprio código ou da arquitetura.
- `severity`: `info` (conhecido, sem risco próximo), `warn` (vai apertar com o crescimento), `crit` (já é gargalo ou risco de queda).
- Na página, o nó só ganha o estilo de alerta quando o usuário clica no limite na lista.

**recommendation node**: igual a um node, mais `why`, `priority` (`alta`, `media` ou `baixa`), `effort`, `cost`, `resolves` (ids dos limites que ela resolve) e `improves` (ids dos nós existentes que ela melhora). Ligue cada recomendação por `recommendations.edges` ou `improves`: sem conexão própria, a página a liga com uma seta "melhora" a cada nó de `improves`; sem os dois, o `validate` avisa que ela fica solta. Os ids não podem repetir ids de nós existentes.

**recommendations.edges**: conexões do mapa recomendado (podem ligar nós existentes e recomendados). **remove_edges**: conexões atuais que a recomendação substitui (aparecem tracejadas em vermelho).

## Fluxos de código (`flows`)

Guia completo em `code-flows.md`. Cada fluxo é uma rota ou job, com os passos que a requisição percorre no código.

```json
"flows": [
  {
    "id": "post-orders",
    "label": "Criar pedido",
    "method": "POST",
    "route": "/api/orders",
    "node": "api",
    "description": "Cria o pedido, abre a cobrança e avisa o worker.",
    "steps": [
      { "id": "router", "label": "Rota POST /api/orders", "type": "route", "file": "src/routes/orders.ts", "lines": "1-15", "symbol": "ordersRouter.post", "summary": "Registra a rota e encadeia auth e validação." },
      { "id": "auth-mw", "label": "requireAuth", "type": "middleware", "file": "src/middlewares/auth.ts", "lines": "1-17", "node": "auth", "summary": "Valida o token; sem token válido responde 401." },
      { "id": "action", "label": "createOrder", "type": "action", "file": "src/actions/create-order.ts", "lines": "1-20", "node": "payments", "summary": "Calcula o total, grava o pedido e cria a cobrança." }
    ],
    "edges": [
      { "from": "router", "to": "auth-mw", "label": "next()" },
      { "from": "auth-mw", "to": "action" }
    ],
    "recommendations": {
      "steps": [
        { "id": "idem-mw", "label": "idempotency", "type": "middleware", "file": "src/middlewares/idempotency.ts", "summary": "Devolve a mesma resposta para a mesma Idempotency-Key.", "why": "Retry do cliente cria pedido duplicado.", "priority": "alta", "effort": "baixo", "code": "export async function idempotency(req, res, next) { ... }" }
      ],
      "edges": [ { "from": "auth-mw", "to": "idem-mw" }, { "from": "idem-mw", "to": "action" } ],
      "remove_edges": [ { "from": "auth-mw", "to": "action" } ],
      "changes": [
        { "step": "action", "label": "Transação com outbox", "why": "Pedido e evento gravados juntos.", "priority": "alta", "effort": "médio", "code": "export async function createOrder(...) { ... }" }
      ]
    }
  }
]
```

**flow**: `id` (a-z, 0-9, `-`, `_`), `label` e/ou `route`, `method` (`GET`, `POST`... ou `CRON`, `EVENT`, `JOB` para o que não é HTTP), `node` (nó de infraestrutura onde o fluxo roda), `description`, `steps`, `edges` opcional e `recommendations`.

**step**: `id` único no fluxo, `label`, `type` (`route`, `middleware`, `validator`, `controller`, `action`, `service`, `repository`, `model`, `database`, `external`, `queue`, `job`, `response`, `util`, `config`, `test`), `summary` (o que faz), `file` (caminho relativo à raiz do projeto), `lines` (`"10-42"` ou `"10"`), `symbol`, `lang` (deduzido da extensão se faltar), `node` (nó do mapa que o passo usa) e `code` (opcional).

**code**: sem `code`, o `sd.py` lê `file` + `lines` do disco ao gerar a página (até 400 linhas). Use `code` só para passos recomendados e para apps novos, em que o arquivo ainda não existe. O `file` não pode sair da raiz do projeto (`..`, caminho absoluto) nem apontar para `.env*`, chaves (`.pem`, `.key`) ou arquivos de credenciais.

**edges**: sem `edges`, os passos ficam ligados em linha, na ordem da lista. Use `edges` quando o fluxo se ramifica (ex.: o controller chama a action e depois responde).

**recommendations**: `steps` (passos novos, com `why`, `priority`, `effort` e `code` sugerido), `edges` (conexões do fluxo recomendado), `remove_edges` (conexões atuais que saem) e `changes` (mudança num passo existente: `step`, `label`, `why`, `priority`, `effort` e `code` sugerido). Os ids de `steps` recomendados não podem repetir ids de passos atuais.

## Jornadas (`journeys`)

Guia completo em `journeys.md`. Cada jornada é o passo a passo de uma funcionalidade do ponto de vista de quem usa, com as etapas do sistema no meio.

```json
"journeys": [
  {
    "id": "excluir-cliente",
    "label": "Excluir cliente",
    "description": "Owner exclui um cliente e os dados ligados a ele.",
    "steps": [
      { "id": "clica", "label": "Clica em Excluir cliente", "type": "user", "summary": "Na ficha do cliente, menu ... > Excluir." },
      { "id": "confirma", "label": "Digita o nome para confirmar", "type": "ui", "summary": "Modal pede o nome do cliente; o botão só libera com o texto igual." },
      { "id": "apaga", "label": "Exclui no banco", "type": "system", "node": "db", "flow": "delete-client", "flow_step": "rpc", "summary": "RPC apaga o cliente; a RLS recusa quem não é owner." },
      { "id": "erro", "label": "Mostra o erro", "type": "ui", "summary": "Toast com a mensagem; o cliente continua na lista." },
      { "id": "fim", "label": "Volta para a lista de clientes", "type": "end" }
    ],
    "edges": [
      { "from": "clica", "to": "confirma" },
      { "from": "confirma", "to": "apaga", "label": "nome confere" },
      { "from": "apaga", "to": "fim", "label": "ok" },
      { "from": "apaga", "to": "erro", "label": "falhou" }
    ],
    "recommendations": {
      "steps": [ { "id": "aviso", "label": "Avisa o que será apagado", "type": "ui", "summary": "Lista projetos e tarefas que somem junto.", "why": "Hoje a exclusão leva os projetos sem avisar.", "priority": "alta", "effort": "baixo" } ],
      "edges": [ { "from": "clica", "to": "aviso" }, { "from": "aviso", "to": "confirma" } ],
      "remove_edges": [ { "from": "clica", "to": "confirma" } ],
      "changes": [ { "step": "fim", "label": "Mostrar desfazer", "summary": "Toast com Desfazer por 10 s.", "why": "Exclusão por engano não tem volta.", "priority": "media", "effort": "médio" } ]
    }
  }
]
```

**journey**: `id`, `label` (obrigatório), `description`, `areas` (pastas de feature ou segmentos de rota que a jornada cobre, usados pelo `check`), `steps`, `edges` opcional (sem elas, as etapas seguem em linha) e `recommendations`.

**step**: `id`, `label`, `type` (`user` = ação de quem usa, `ui` = o que a tela mostra ou faz, `system` = processamento no backend, `external` = serviço de terceiro, `decision` = escolha ou verificação que ramifica, `end` = onde a jornada termina), `summary`, `node` (nó do mapa) e `flow` + `flow_step` (fluxo de código e passo que executam a etapa; na página viram links). Sem `file` nem `code`: o código fica no fluxo de código.

**recommendations**: igual à dos fluxos de código, sem `code`. Em `changes`, `summary` diz como a etapa deve ficar.

No topo do mapa, `journey_skip` (`{"landing": "página de marketing"}`) lista as áreas sem jornada de propósito, com o motivo; o `check` aponta cada área que não está em nenhum `areas` nem em `journey_skip`.

O `validate` avisa quando `node`, `flow` ou `flow_step` não existem. Jornadas não passam por proposta: edite `journeys` direto no `map.json`.

## Proposta (entrada do `sd.py propose`)

```json
{
  "title": "Adicionar Redis para cache de sessões",
  "summary": "Sessões e consultas frequentes saem do Postgres.",
  "reason": "Resolve o limite de 60 conexões do banco nos horários de pico.",
  "add_nodes": [
    { "id": "redis", "label": "Redis", "type": "cache", "tech": "Redis 7", "logo": "redis", "description": "Cache de sessão e rate limit." }
  ],
  "change_nodes": [
    { "id": "api", "patch": { "description": "API com cache de leitura." }, "note": "Passa a ler do Redis antes do banco." }
  ],
  "remove_nodes": [],
  "add_edges": [ { "from": "api", "to": "redis", "label": "TCP 6379" } ],
  "remove_edges": [],
  "add_limits": [
    { "id": "redis-mem", "node": "redis", "scope": "hosting", "severity": "info", "label": "Memória", "value": "256 MB reservados" }
  ],
  "remove_limits": [],
  "implements_recommendations": ["redis"],
  "tasks": [ { "id": "migrar-sessoes", "label": "Migrar as sessões para o Redis" } ]
}
```

A proposta também aceita `add_flows` (fluxos novos, no formato acima), `change_flows` (fluxos inteiros que substituem os de mesmo `id`) e `remove_flows` (ids). Eles são aplicados no `finalize` e, enquanto a proposta está aberta, aparecem na aba Fluxo de código marcados como propostos. Fluxos não viram itens rastreáveis: use `tasks` para acompanhar a implementação.

Cada nó em `add_nodes`, `change_nodes` e `remove_nodes` e cada item de `tasks` vira um item rastreável (`sd.py set <id> <estado>`). Estados: `waiting`, `in_progress`, `done` e `blocked`. Se o `id` de um item de `add_nodes` for o de uma recomendação, ela vira nó real e sai das recomendações ao finalizar.

Num projeto novo (Modo 2), a proposta inicial costuma ter `add_nodes`, `add_edges`, `add_limits`, `add_flows` (a estrutura de código planejada das rotas principais) e `tasks`.

## Ciclo de status da atualização

`proposed` (aguardando aprovação) -> `approved` -> `in_progress` -> `finalize` (a atualização some). Desvio: `rejected`.
