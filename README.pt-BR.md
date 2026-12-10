<div align="center">

<img src="docs/screenshots/mapa-detalhado.png" alt="Mapa de arquitetura no modo detalhado, com logos" width="100%">

# system-design-skill

**O mapa de arquitetura do seu projeto, vivo e revisável, para você e para a sua IA.**

![Python 3](https://img.shields.io/badge/Python-3-blue)
![Sem dependências](https://img.shields.io/badge/depend%C3%AAncias-nenhuma-lightgrey)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue)](LICENSE)

[Capturas](#capturas) • [Instalação](#instalação) • [Atualização](#atualização) • [Uso](#uso) • [O que o init altera](#o-que-o-init-altera-no-projeto) • [Confidencialidade](#confidencialidade) • [O que sai da sua máquina](#o-que-sai-da-sua-máquina)

<a href="README.md">English</a> • Português

</div>

O system-design é uma skill para agentes de IA. Ela guarda a arquitetura do projeto em `.system-design/` (componentes, conexões, limites de capacidade, recomendações e vulnerabilidades das dependências) e mostra tudo numa página local no estilo n8n.

Ela também mapeia **fluxos de código**: para cada rota importante (por exemplo `POST /api/orders`), o caminho que a requisição faz no código (rota, middlewares, validação, controller, action, repositório, resposta), com o código de cada arquivo e um resumo do que ele faz. O botão **Com recomendações** mostra os passos novos sugeridos e as mudanças de código sugeridas.

E mapeia **jornadas**: cada funcionalidade passo a passo do ponto de vista de quem usa (clique, tela, sistema, terceiro), com ramificações para cancelar, erro e link vencido, ligadas aos componentes e aos fluxos de código que executam cada etapa.

A IA lê um resumo do mapa antes de mexer em backend. Quando uma tarefa muda o fluxo (novo banco, fila, API externa, deploy), ela propõe a mudança, você aprova na página e só então ela implementa, marcando o progresso em tempo real.

## Capturas

O mapa mostra os componentes e as conexões. O botão do canto inferior alterna entre o modo simplificado (ícones por tipo) e o detalhado (logos e tecnologias). O tema claro e o escuro seguem o sistema.

<p align="center">
  <img src="docs/screenshots/mapa-simplificado.png" alt="Mapa no modo simplificado" width="49%">
  <img src="docs/screenshots/mapa-claro.png" alt="Mapa no tema claro" width="49%">
</p>

O botão **Com recomendações**, no canto inferior direito da aba **Infraestrutura**, desenha a arquitetura sugerida sobre a atual: o que entra fica tracejado em roxo e o que sai, em vermelho.

<p align="center">
  <img src="docs/screenshots/recomendacoes-mapa.png" alt="Mapa com recomendações, modo detalhado" width="100%">
</p>

<p align="center">
  <img src="docs/screenshots/recomendacoes-mapa-simplificado.png" alt="Mapa com recomendações, modo simplificado" width="49%">
  <img src="docs/screenshots/recomendacoes-lista.png" alt="Lista de recomendações com prioridade, esforço e custo" width="49%">
</p>

Abaixo do mapa ficam as listas de limitações e de vulnerabilidades das dependências. Clicar numa limitação destaca o componente afetado no mapa.

<p align="center">
  <img src="docs/screenshots/limitacoes.png" alt="Lista de limitações por severidade" width="100%">
</p>

<p align="center">
  <img src="docs/screenshots/cves.png" alt="Lista de CVEs com a versão corrigida" width="100%">
</p>

A aba **Fluxo de código** desenha uma rota por vez. Escolha a rota no topo; cada passo vira um nó com o seu arquivo. Clicar num passo abre o resumo, o arquivo com as linhas e o código com realce de sintaxe. Sem código no JSON, o `sd.py` lê o trecho do arquivo no disco, então a página acompanha o código.

<p align="center">
  <img src="docs/screenshots/fluxo-codigo.png" alt="Fluxo de código do POST /api/orders: rota, middlewares, validação, controller, action, repositório e resposta" width="100%">
</p>

<p align="center">
  <img src="docs/screenshots/fluxo-codigo-arquivo.png" alt="Painel do passo com resumo, arquivo, componente ligado e código" width="100%">
</p>

A lista **CVEs** do fluxo mostra só as vulnerabilidades dos pacotes que os arquivos dele importam, direto ou pelas dependências deles, e marca no mapa o passo afetado.

O botão **Com recomendações** acrescenta os passos sugeridos (tracejado roxo, como um middleware de idempotência), marca os passos cujo código deve mudar (azul, com as visões *Atual* e *Sugerido*) e as conexões que saem (tracejado vermelho). Cada recomendação tem um botão que copia um pedido pronto, com o código sugerido, para colar no agente.

<p align="center">
  <img src="docs/screenshots/fluxo-codigo-recomendacoes.png" alt="Fluxo de código com passos recomendados" width="49%">
  <img src="docs/screenshots/fluxo-codigo-sugerido.png" alt="Código atual e sugerido de um passo" width="49%">
</p>

A aba **Jornadas** desenha uma jornada por vez, como "excluir cliente > confirmar > excluir no banco > voltar para a lista". Cada etapa mostra quem age (usuário, interface, sistema, externo, decisão, fim), e as linhas ramificam com rótulos curtos. Clicar numa etapa abre o resumo e os links para o componente da infraestrutura e para o passo do fluxo de código que a executa; o painel do fluxo de código tem o link de volta para as jornadas que o usam. Com recomendações, aparecem as etapas que faltam (confirmação, aviso, desfazer, notificação), as etapas a mudar e as linhas que saem.

O mapa cobre todas as áreas do app, não só o que aparece na infraestrutura: cada jornada lista as `areas` que cobre, as áreas deixadas de fora de propósito vão para `journey_skip` com o motivo, e o `sd.py check` lista cada pasta de feature (ou rota do Next.js) sem jornada.

> [!NOTE]
> Os dados das capturas vêm de [`examples/`](examples) e são fictícios.

> [!NOTE]
> Projeto independente. A skill usa só a biblioteca padrão do Python 3.

## Testar a demonstração

Veja a página com uma loja fictícia (infraestrutura, 4 fluxos de código, 4 jornadas e CVEs) sem mapear um projeto:

```bash
git clone https://github.com/CarlosAllberto/system-design-skill
cd system-design-skill
python3 scripts/sd.py demo --open
```

Se a skill já está instalada, rode o mesmo comando com a cópia instalada (no Claude Code, `python3 ~/.claude/skills/system-design/scripts/sd.py demo --open`) ou, num projeto já mapeado, `python3 .system-design/sd.py demo --open`.

O comando copia [`examples/map.example.json`](examples/map.example.json) e [`examples/cves.example.json`](examples/cves.example.json) para uma pasta temporária nova, gera a página e a serve em `http://localhost:4747/` (Ctrl+C para parar). Ele nunca mexe nos seus projetos: não grava `AGENTS.md` nem `.gitignore`. Opções: `--port 4800` para outra porta, `--dir demo-sd` para guardar a pasta onde você quiser (precisa ser nova ou vazia) e `--no-serve` para só gerar a página. A pasta também tem pastas em `src/features/`, então o `sd.py check` dentro dela mostra a checagem de cobertura das jornadas.

## Instalação

```bash
npx skills add CarlosAllberto/system-design-skill
```

O comando instala a skill nos agentes compatíveis que você usa. O repositório se chama `system-design-skill`, mas a skill instalada se chama `system-design`, nome definido no `SKILL.md`. Requisito: Python 3 (no Windows o comando pode ser `python`).

## Atualização

**Atualizar a skill.** Rode `npx skills add CarlosAllberto/system-design-skill` de novo. Ele baixa a versão mais recente do GitHub.

**Levar a versão nova para um projeto já mapeado.** Peça ao agente "atualize o system design deste projeto", ou rode:

```bash
python3 <caminho da skill>/scripts/sd.py init
python3 .system-design/sd.py build
```

O `init` só recopia o `sd.py` e a página. O mapa, os fluxos, o histórico e as CVEs são mantidos. O `build` avisa quando a cópia do projeto é mais antiga que a skill instalada, e `python3 .system-design/sd.py version` mostra a versão.

**Reler o projeto depois que o código mudou fora do agente.** Peça ao agente para ressincronizar o mapa (Modo 5). Para fazer à mão, `python3 .system-design/sd.py check` lista o que divergiu do código e `check --fix` corrige as faixas de linhas dos passos dos fluxos. Mudança de infraestrutura continua passando pela proposta com aprovação. Depois de mudar dependências, rode `sd.py cves` de novo.

## Uso

Peça ao agente algo como "mapeie o system design deste projeto". A skill tem 5 modos:

| Modo | Quando | O que acontece |
| --- | --- | --- |
| 1. Mapear um projeto existente | O projeto já tem código | A IA lê o código, faz todas as perguntas numa rodada só e escreve o `map.json` com nós, conexões, limites, recomendações e os fluxos de código das rotas principais |
| 2. Desenhar um backend novo | App novo, sem backend | A arquitetura alvo e os fluxos de código planejados (com código inicial) viram uma proposta com tarefas de implementação |
| 3. Propor antes de mudar o fluxo | Novo componente, banco, fila, cache, API externa, autenticação ou deploy | A IA registra a proposta e espera você aprovar na aba Atualização |
| 4. Executar a atualização aprovada | Depois da aprovação | Cada item passa por `waiting`, `in_progress` e `done`; no fim o `finalize` atualiza o mapa |
| 5. Ressincronizar com o código | O código mudou fora do agente, ou depois de atualizar a skill | A IA parte do mapa atual, roda o `check`, corrige as linhas dos fluxos, propõe as mudanças de infraestrutura para aprovação e refaz as CVEs se as dependências mudaram |

Para mapear só o código de uma rota, peça algo como "mapeie o fluxo de código de api/users" ou "mostre o fluxo de código do POST /api/orders com recomendações".

Comandos úteis, a partir da raiz do projeto:

```bash
python3 .system-design/sd.py serve --open
python3 .system-design/sd.py cves
python3 .system-design/sd.py build
python3 .system-design/sd.py check
python3 .system-design/sd.py version
```

Para abrir o mapa de exemplo, rode `sd.py demo` (veja [Testar a demonstração](#testar-a-demonstração)).

## O que o init altera no projeto

O `sd.py init` cria a pasta `.system-design/` e mexe só nisto:

- **`AGENTS.md`:** acrescenta um bloco entre `<!-- system-design:start -->` e `<!-- system-design:end -->` com uma linha condicional ("se existir `.system-design/AI-MAP.md`, leia"). O resto do arquivo não é tocado, e rodar o `init` de novo não duplica nada.
- **`CLAUDE.md`:** só remove o bloco do system-design, se existir. Se o arquivo não importar o `AGENTS.md`, o `init` avisa.
- **`.gitignore`:** adiciona `.system-design/`.

## Confidencialidade

A pasta `.system-design/` descreve a arquitetura, os limites e as vulnerabilidades do projeto. Se vazar, vira um roteiro de ataque.

- Não faça commit dela nem cole o conteúdo em issue, PR, chat público ou serviço externo. O `index.html` gerado também embute o código dos passos dos fluxos.
- O `init` põe a pasta no `.gitignore` e avisa se o git já rastreia algum arquivo dela.
- Para backup, guarde a pasta num lugar privado.

## O que sai da sua máquina

Só isto:

1. `sd.py cves` envia nomes e versões de pacotes ao [OSV](https://osv.dev).
2. A página pede ao [Simple Icons](https://simpleicons.org) os logos pelo slug da marca. Para desligar, ponha `"logos": false` em `project` no `map.json`.
3. A página pede a fonte Inter ao Google Fonts.

Nenhum conteúdo do `map.json` (nomes de projeto, limites, descrições) é enviado a terceiros.

## Estrutura

```
system-design-skill/
├── SKILL.md          Instruções para o agente
├── scripts/sd.py     CLI do ciclo de vida (propose, approve, set, finalize, cves, check, serve, demo)
├── assets/viewer.html Página do mapa
├── docs/screenshots/ Capturas do README
├── references/       Esquema do map.json, fluxos de código, jornadas, limites, recomendações, app novo
└── examples/         Mapa de exemplo
```

## Licença

[MIT](LICENSE)
