# Handoff: estado do projeto para retomada

> Leia este arquivo primeiro ao retomar o projeto. Depois leia, nesta ordem:
> 1. Playbook DocuSign compartilhado (skill `docusign-demo-playbook`, clone de https://github.com/ArthurPuccinelli/docusign-demo-playbook em `~/.claude/skills/`): conhecimento reutilizável. Os hooks fazem `git pull` e injetam o índice no início da sessão; aprendizados viram PR via `scripts/contribute.sh`. Instalação: [`DEMO-PLAYBOOK.md`](DEMO-PLAYBOOK.md).
> 2. Casos de uso (roteiro e IDs de cada um):
>    - [`demos/caixa-vida-previdencia.md`](demos/caixa-vida-previdencia.md): POPs (formulários manuais);
>    - [`demos/icatu-adesao-branding.md`](demos/icatu-adesao-branding.md): Termo de Adesão, âncoras, cláusulas e branding por parceiro.
>    - [`demos/gestao-procuracoes.md`](demos/gestao-procuracoes.md): D3, emissão de procurações pelo Agreement Desk (fora do portal).
>    - [`demos/verificacao-poderes.md`](demos/verificacao-poderes.md): D4, verificação de poderes com agente próprio (fora do portal).
>    - [`demos/compras-indiretos.md`](demos/compras-indiretos.md): Compras Indiretos, novo contrato pedido por e-mail → agentes → aprovação → minuta padrão (fora do portal, sem código de demo).
> 3. [`../public/demo-map.html`](../public/demo-map.html): mapa da demo para o apresentador, publicado em `/demo-map`.
>
> Última atualização: **03/12/2026** (noite: Compras Indiretos).
>
> Guia de uso de todas as demos (o que faz, passo a passo, o que falar): doc compartilhável https://claude.ai/artifact/45HY5J8bPZQRWj22Ju6ufP

## 1. O que é
**Fontara Seguros** é uma seguradora fictícia: um portal (Next.js 14 + Tailwind, Netlify) que serve de **vitrine de demos DocuSign IAM**. O projeto é o Fontara, não um cliente. Casos de uso de mercado inspiram as demos:
- **Caixa Vida e Previdência:** "zerar os POPs" (formulários manuais). Demos H1–V4.
- **Icatu:** Termo de Adesão com documento do sistema (âncoras), cláusulas variáveis e branding por parceiro. Demo V5, página `/adesao`.
- **Jurídico de grupo financeiro:** emissão de procurações (D3) e verificação de quem tem poderes para assinar (D4), 100% na plataforma.

- **Público:** https://fontaraseguros.netlify.app
- **Mapa da demo:** https://fontaraseguros.netlify.app/demo-map
- **Roteiro:** https://fontaraseguros.netlify.app/demo
- **Conta DocuSign demo:** "Fontara Financial", `ec21792a-93fd-42e6-b819-8ae005bf5023`, ambiente developer (`apps-d` / `demo.docusign.net`).

## 2. Regras de trabalho (preferências do usuário)
- Responder em **pt-BR**.
- **Nunca** ler nem imprimir `.env.local` (tem a chave privada). Scripts podem carregá-lo em tempo de execução.
- O usuário faz o login na DocuSign e clica em consentimentos/OAuth. Nunca digitar senha.
- **Envio real** de envelope ou mensagem só com autorização.
  - E-mail de teste autorizado: `arthurdocusign+IAM@gmail.com`.
  - Para WhatsApp, confirmar o número antes de enviar.
- **Commit e push só quando pedido.** O remoto se chama **`Fontara-Seguros`**, não `origin`. Push com:
  `git -c credential.helper= -c credential.helper='!gh auth git-credential' push Fontara-Seguros main`
  O Netlify publica sozinho em cerca de 1 min.
- Não rodar `npm run build` com o `npm run dev` ativo, porque os dois compartilham `.next`.
- O dev server vem de `.claude/launch.json` ("dev", porta 3000).
- O conhecimento genérico vai para o playbook global (`~/.claude/skills/docusign-demo-playbook/PLAYBOOK.md`), com data e sem IDs de cliente. O que é específico da Caixa vai para `demos/caixa-vida-previdencia.md`.
- **Estilo de UI pedido:**
  - Áreas logadas sem "cara de IA": nada de grade de cards com ícone colorido nem gradiente. Preferir layout editorial (listas, tabelas, linhas finas).
  - Modais de embed simples: sem título, borda navy (`EmbedShell`).
  - Menu da home em uma linha só.

## 3. Mapa das demos
| Código | Onde | O que mostra | Peças DocuSign |
|---|---|---|---|
| H1 | Home → Cotação → Assinar agora | Formulário do portal → proposta **Doc Gen por API** → assinatura embarcada (Focused View ⇄ Clássica) | Template Doc Gen `fe5d08f8` |
| H2 | Home → Como funciona → Contrate agora | Workflow embarcado (Web Form → ramificação por produto → **Modelos de documentos** → assinatura → Salesforce) | Workflow `0359ae48` |
| C1 | Área do Cliente → PGBL → Resgatar ou portar | Web Form pré-preenchido por API, embarcado, com regras condicionais → assinatura embarcada | Web Form `b5a06678`, template `87db4535` |
| C2 | Área do Cliente → Pendências → Confirmar agora | Workflow embarcado com Salesforce (sem documento) | Workflow `98e2f24c` |
| C3 | Área do Cliente → Documentos | Navigator filtrado pelo CPF do perfil | Agreement Manager |
| C4 | Área do Cliente → Contratação pelo WhatsApp (e Canal POP-VP-002) | Plano → celular → envelope com **entrega por WhatsApp** → trilha de status por polling | Template PF `8e999bc2` via compositeTemplates |
| C5 | Área do Cliente → produto → Alterar beneficiários | Formulário do portal → modelo de envelope ligado a um **Modelo de documento** (tabela dinâmica + cláusulas condicionais + assinatura no modelo) → assinatura embarcada (Focused View ⇄ Clássica) | Modelo de documento `52cca5f1`, modelo de envelope `fdd421a2` |
| V1 | Canal → Jornadas → POP-VP-001 → Formulário do portal | Form nativo PF/PJ (representantes, testemunhas) → trigger do workflow com 30 variáveis | Workflow `824dd961`, templates PF `8e999bc2` / PJ `d47237d8` |
| V2 | Canal → mesma jornada → Experiência embarcada | Igual à H2 | Workflow `0359ae48` |
| V3 | Canal → Acompanhamento | Instâncias de workflow e envelopes (refresh a cada 15 s) | Maestro + eSignature |
| V4 | Canal → Contratos | Busca Navigator por CPF/CNPJ e vencimento (14 contratos legados) | Agreement Manager |
| V5 | Canal → Termo de Adesão (página `/adesao`) | Brand escolhida por API (Icatu / Fontara Seguros) → documento do sistema com **âncoras** (upload de PDF/.docx ou exemplo .docx) **ou** modelo de documento com **cláusulas** → embarcado / e-mail / SMS / WhatsApp / e-mail + aviso → **SMS Auth ou IDV** → status; ícone `{ }` mostra o payload | Brands `91a565bd` / `d7892dc7`; modelo de documento `6b2b5927`, modelo de envelope `4555f2f2` |
| D1, D2 | Fora do portal | Console DocuSign; Claude + Docusign MCP | — |
| D3 | Fora do portal: Agreement Desk → pedido "Procuração" | Matriz de alçadas (lookup) → modelo de documento → 2 diretores com IDV → Agreement Manager (tipo "Procuração Corporativa") + painel no Insights | Workflow `0d8d4587`, modelo de documento `907187cd`, painel `1c1effce` |
| D4 | Fora do portal: Agreement Desk → pedido "Assinatura com poderes" | Agente próprio lê o documento anexado, identifica o poder, busca a procuração vigente e posta no pedido quem assina; envio manual | Workflow `97dd2307`, agente "Fontara Verificador de Poderes" |

**Modelos de documentos** (biblioteca Doc Gen) aparecem em **H2, V2 e C5**. Em H2 e V2:
- Vida usa "Proposta padrão Vida".
- Empresarial e Auto usam "Empresarial e Patrimonial".

## 4. Código: onde está cada coisa
- `src/lib/docusign/auth.ts`:
  - JWT com cache e `ConsentRequiredError`.
  - `dsFetch` faz uma nova tentativa em falha de rede e mostra `err.cause` no erro.
- `src/lib/docusign/esign.ts`:
  - recipient view (Focused View);
  - `createProposalEnvelope` (H1, Doc Gen: rascunho → `docGenFormFields` → envio);
  - `buildCotacaoFields` (coberturas e prêmio por produto);
  - `createWhatsAppProposal` / `getWhatsAppStatus` (C4);
  - `createBeneficiariosEnvelope` (C5: campos por label + tabela dinâmica `TableRow`).
- `src/lib/docusign/adesao.ts` (V5): `createAdesaoEnvelope` (âncoras ou modelo, canal, SMS Auth/IDV, `apiCalls` para a gaveta `{ }`), `getAdesaoStatus`. `ADESAO_MODELO_TEMPLATE_ID` vazio = variação "modelo" indisponível.
- `src/lib/docusign/brands.ts`: lista as brands Icatu/Fontara Seguros e serve o logo. Elas são criadas por `scripts/ensure-brands.mjs`.
- `src/lib/adesao/`: `types.ts` (canais, autenticação, âncoras, cláusulas) e `termoSistema.ts` (preenche o .docx "do sistema" com jszip; o .docx vem de `docs/demos/assets/build_termo_sistema.py`, embutido em `termoSistemaDocx.ts`).
- `src/lib/docusign/{maestro,webforms,navigator,demo-data}.ts`.
- `src/lib/crm.ts`: mapa CPF/CNPJ → nome. A IA do Navigator não extrai documento.
- `src/lib/journeys.ts`: catálogo de POPs. Novo POP = nova entrada.
- `src/lib/embedMode.ts`: preferência Focused View/Clássica no localStorage.
- **Rotas** (`src/app/api/docusign/`): `maestro`, `maestro/instances`, `webforms/instance`, `signing-view`, `envelope` (H1), `envelopes`, `agreements`, `whatsapp` (POST envia, GET status), `beneficiarios` (C5), `adesao` (V5: POST multipart; GET `?exemplo`, `?status`, `?config`), `brands` (V5: lista; `?logo=`), `consent`.
- **Componentes principais:**
  - `EmbedShell`, `SigningEmbed` (aceita `buttonColor`), `WebFormJourney`, `WhatsAppJourney`, `BeneficiariosJourney`, `AdesaoLab` + `ApiPayloadDrawer` (V5).
  - `JourneyForm`, `MaestroModal`, `DocusignEmbedModal`, `AgreementSearch`, `CotacaoForm`.
- **Páginas:**
  - `/area-cliente`: visão de conta com produtos, pendências e serviços.
  - `/canal` (layout com cabeçalho em uma linha):
    - aba Jornadas: cliente em atendimento + tabela de POPs;
    - `nova-jornada/[slug]`;
    - `acompanhamento`;
    - `contratos`.
- **Scripts** (criam templates por API e carregam `.env.local`):
  - `scripts/create-proposta-templates.mjs`;
  - `scripts/create-resgate-template.mjs`;
  - `scripts/create-cotacao-template.mjs`. É idempotente: reaproveita um template de mesmo nome sem documento; `--force` cria outro.
  - `scripts/ensure-brands.mjs`. Idempotente: cria as brands Icatu e Fontara Seguros e atualiza as cores; `--logos` reenvia os logos de `public/brands/`.
- **Ativos:**
  - `docs/demos/assets/build_proposta_seguro.py` (python-docx; gera o .docx da cotação com o logo `doc-gen/fontara-logo.png`);
  - `generate.py` (contratos legados e PDFs das propostas).

## 5. Estado dos artefatos na conta (17/11/2026)
| Artefato | ID | Estado |
|---|---|---|
| Workflow "Fontara Seguros - Proposta PF/PJ (API)" | `824dd961-5586-4eea-b3af-52d2c3e927f9` | publicado, validado PF e PJ |
| Workflow "Onboarding de cliente portal" | `0359ae48-47dc-45be-a7b8-9ae20894eaba` | publicado; ramo Auto testado |
| Workflow "Portal atualizacao de cadastro Salesforce" | `98e2f24c-e903-4692-b599-21fd8214e04e` | publicado |
| Web Form Resgate/Portabilidade | `b5a06678-688d-4243-952f-f0dccb9a19c7` | ativo |
| Template Doc Gen "Proposta de Seguro (Cotacao)" | `fe5d08f8-ae51-40db-9b08-f1a69ad36351` | ativo (H1) |
| Templates eSignature Proposta PF / PJ | `8e999bc2-0e93-4917-84b3-315fc0ae97f9` / `d47237d8-e695-4b77-93a8-5164b581d29f` | ativos (V1, C4) |
| Modelo de documento "Fontara Seguros - Alteração Beneficiários" | `52cca5f1-a378-444e-aede-600250756e12` | publicado (v4), usado pelo modelo de envelope `fdd421a2` (C5) |
| Modelo de documento "Proposta de Adesao PF" | `92a21226-566d-4792-90de-750de2eff402` | **não publicado, sem campos mapeados; nenhuma demo usa** |
| Agreement Manager "Legados Vida e Previdencia" | 14 PDFs | processados |
| Brand "Icatu" | `91a565bd-ba06-404f-986a-c6a4f30d20e7` | criada 02/12, com logo (V5) |
| Brand "Fontara Seguros" | `d7892dc7-b525-4633-a1c7-7d119eccb93a` | criada 02/12, com logo (V5) |
| Modelo de documento "Fontara - Termo de Adesão Previdência" | `6b2b5927-3326-4f48-bfcd-32c9ee48841d` | publicado 02/12 (V5) |
| Modelo de envelope "Fontara - Termo de Adesao Previdencia (portal)" | `4555f2f2-ee91-40ad-a9a8-ab88a056d031` | criado 02/12 (V5) |
| Workflow "Fontara Financial - Requisições por Email" | `d2b3df0d-7885-437c-8547-e42cd5a0f427` | 03/12: **publicado** com 22 etapas (2 agentes, aprovações por alçada, minuta padrão, checagem de e-mail antes da assinatura). Testado: REQ-0113 (envelope enviado), REQ-0114 (Outro), REQ-0115 (Jurídico). Ver `demos/compras-indiretos.md` |
| Agentes "Fontara Triagem Compras" / "Fontara Dados Contrato" | Agent Studio | publicados 03/12 (Compras Indiretos); máx. 5 saídas por agente; dados incompletos não bloqueiam |
| Modelo de documento "Fontara – Contrato Compras Indiretos (minuta padrão)" | `cb21ee58-379f-4c21-a8fd-a5ac0af0f484` | publicado 03/12. O v1 `7e6e68e8` (13 campos) não é usado e pode ser apagado |

Limpo em 17/11: o rascunho do workflow "Fluxo de Proposta de Adesão por API", os templates "TESTE docgen api" e os envelopes de teste. Não há workflow em rascunho nosso.

## 6. Pendências
**Usuário:**
- [ ] Conferir **C1 Resgate** no site publicado, abrindo e trocando Focused View ⇄ Clássica. Antes da correção dava "fetch failed"; foi uma falha de rede passageira, e agora há uma nova tentativa automática.

- [ ] **V5:** autorizar envios reais por canal (e-mail, SMS, WhatsApp, SMS Auth, IDV) para validar a trilha.

- [ ] **D4:** publicar o workflow `97dd2307` com a etapa "Send Message from a Request" (a caixa de declaração é do usuário) e refazer o teste do caso 5; depois os casos 3, 1 e 2.
- [ ] **D3:** teste ponta a ponta (3 casos) e `ds agm test --run` quando a extração da PRC-0111 e da PRC-0106 terminar.

- [ ] **Compras Indiretos:** workflow publicado e testado (REQ-0113/0114/0115). Falta: assinar o envelope do REQ-0113 (status "Assinado") e testar os e-mails 04 (incompleto, modelo Fontara) e 02 (acima de R$ 1 mi). Opcional: apagar o modelo de documento v1 `7e6e68e8`, subir `assets/compras/existente/` no Agreement Manager (alerta de duplicidade).

**Opcional (decidir se vale):**
- [ ] Mapear os campos do modelo de documento `92a21226` (PF) e criar o PJ, para mostrar a biblioteca Modelos de documentos também no V1. Hoje o V1 usa template eSignature e funciona. Se decidir que não vale, o `92a21226` pode ser apagado.

**Claude:**
- [ ] Antes de encerrar uma sessão, conferir `git status -sb`: se aparecer "ahead", há commits sem push.
- [ ] Ao mexer em demos, atualizar juntos: `public/demo-map.html`, `src/app/demo/page.tsx`, o runbook da Caixa e o playbook.

## 7. Pegadinhas que já custaram tempo (detalhes no playbook)
- **WhatsApp:**
  - `deliveryMethod` em `templateRoles` é ignorado e o envio volta para e-mail. Use `compositeTemplates` + `inlineTemplates`.
  - WhatsApp não combina com e-mail no mesmo signatário.
- **Doc Gen por API:**
  - O .docx entra num `PUT /templates/{id}/documents/1` separado.
  - O nome do documento precisa terminar em `.docx` (senão, `FORMAT_CONVERSION_ERROR`).
  - O `documentId` do `docGenFormFields` é um GUID.
  - `PUT` de tabs de template não muda `anchorYOffset`: é preciso apagar e recriar.
- **Workflow Builder:**
  - O mapeamento com IA ("Mapeie para mim") desloca campos; confira um a um.
  - Todo ramo precisa de uma etapa para publicar.
  - A sessão expira em cerca de 1 h; salve a cada etapa.
- **Focused View:**
  - Precisa de `frameAncestors` (origem do app + `https://apps-d.docusign.com`) e `messageOrigins`.
  - A URL de assinatura é de uso único; recrie a cada troca de modo.
  - Não existe Focused View dentro de workflow embarcado.
- **Validação visual:** screenshots não mostram o conteúdo dos iframes DocuSign. Valide pela API (abas, PDF do envelope) ou peça ao usuário.
- **Navigator:**
  - A IA não extrai CPF/CNPJ; por isso existe o mapa em `src/lib/crm.ts`.
  - A busca livre diferencia acentos.
- **Limpeza:**
  - Templates: `PUT /folders/recyclebin` com `envelopeIds`.
  - Rascunhos: `PUT status voided` (ficam `deleted`).

## 7b. graphify (grafo de conhecimento do código)
O projeto usa o [graphify](https://github.com/safishamsi/graphify): um grafo com arquivos, funções e relações, que o Claude consulta antes de vasculhar o código.
- **Pasta local:** `graphify-out/` (ignorada pelo git; cada clone gera a sua).
- **Commitado** (vale para todos):
  - seção `## graphify` no `CLAUDE.md`;
  - `.claude/settings.json`, com os hooks `PreToolUse` que sugerem `graphify query/explain` antes de grep/leitura. Eles chamam o `graphify` do PATH e não fazem nada se ele não estiver instalado;
  - `.gitattributes`, com o merge driver do `graph.json`.
- **Por clone** (os git hooks ficam em `.git/hooks`, que não vai para o repositório):
  ```bash
  uv tool install graphifyy        # ou: pipx install graphifyy
  graphify update .                # constrói o grafo (AST, sem custo de LLM)
  graphify hook install            # reconstrói sozinho após commit, checkout, merge e rebase
  ```
- **Uso:** `graphify query "como funciona a assinatura embarcada?"`, `graphify explain "createBeneficiariosEnvelope()"`, `graphify path "CotacaoForm" "createRecipientView"`. O grafo visual fica em `graphify-out/graph.html`.
- **Reconstrução:** roda em segundo plano depois de cada commit, com log em `~/.cache/graphify-rebuild.log`. Mudanças só em docs/imagens precisam de `/graphify --update` no Claude.

## 8. Como verificar rápido
```bash
npx tsc --noEmit -p . && npm run lint
curl -s -X POST localhost:3000/api/docusign/webforms/instance -H 'Content-Type: application/json' -d '{"journey":"resgate-portabilidade","clientUserId":"a@b.com","formValues":{}}' | head -c 120
```
Login simulado: qualquer e-mail e senha. No navegador:
- cliente: `localStorage.fontara_session = {"persona":"cliente","email":"..."}`;
- canal: `{"persona":"vendedor",...}`.
