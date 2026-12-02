# Fontara Seguros — Portal

> **Retomando o projeto? Leia primeiro [`docs/HANDOFF.md`](docs/HANDOFF.md)**: estado atual, mapa das demos, IDs, pendências e regras de trabalho. Responda em pt-BR. O remoto git chama `Fontara-Seguros`; push só quando pedido.

## Stack
- Next.js 14 (App Router) + TypeScript + Tailwind CSS
- Netlify (via `@netlify/plugin-nextjs`; no serverless functions)
- DocuSign IAM: eSignature, Workflow Builder (Maestro), Web Forms, Doc Gen, Navigator
- Authentication: mock login with client/vendor personas, localStorage `fontara_demo_profile`

## Project Structure
```
src/
  app/
    page.tsx                           ← Public home
    layout.tsx
    api/docusign/
      maestro/route.ts                 ← Trigger workflows (Workflow Builder)
      maestro/instances/route.ts       ← Poll workflow status
      envelopes/route.ts               ← List/search envelopes (eSignature)
      envelope/route.ts                ← Cotação H1: Doc Gen template → docGenFormFields → send + recipient view
      whatsapp/route.ts                ← C4: POST envelope delivered by WhatsApp, GET status
      adesao/route.ts                  ← V5: Termo de Adesão (anchors or clause template, channels, SMS Auth, apiCalls)
      brands/route.ts                  ← V5: list Icatu/Fontara Seguros brands, proxy logo
      webforms/instance/route.ts       ← Create Web Form instance
      signing-view/route.ts            ← Embedded Focused View signing
      agreements/route.ts              ← Navigator search + AI insights
      consent/route.ts                 ← JWT consent URL (401 handler)
    area-cliente/
      page.tsx                         ← Client dashboard (maestro, resgate, contratos)
      perfil/page.tsx                  ← Demo profile editor (Maestro + live preview)
      login/page.tsx
    canal/
      page.tsx                         ← Vendor portal
      login/page.tsx
      nova-jornada/[slug]/page.tsx     ← Route journey by catalog slug
      acompanhamento/page.tsx          ← Journey status tracker
      contratos/page.tsx               ← Agreement search
    demo/page.tsx                      ← Public demo showcase
    adesao/page.tsx                    ← V5: Termo de Adesão + partner branding (Icatu use case)
  lib/docusign/
    auth.ts                            ← JWT (cached, 5-min refresh margin), ConsentRequiredError
    maestro.ts                         ← Workflow Builder API
    webforms.ts                        ← Web Forms instance creation + render
    esign.ts                           ← eSignature: recipient view, cotação Doc Gen, WhatsApp
    navigator.ts                       ← Navigator/Agreement Manager queries
    adesao.ts                          ← V5 envelope builder (brandId, anchors, docGen, delivery, SMS auth / IDV)
    brands.ts                          ← Brands list + logo
    demo-data.ts                       ← Mock responses when env vars missing
  lib/
    journeys.ts                        ← Journey catalog (slug, POP code, workflow IDs, modes)
    defaultProfile.ts                  ← Mock personas (PF/PJ with reps/witnesses)
    br.ts                              ← Brazilian helpers (CPF/CNPJ formatting)
    crm.ts                             ← CPF/CNPJ → party name (Navigator AI doesn't extract documents)
    embedMode.ts                       ← Focused View / Clássica preference (localStorage)
    adesao/{types,termoSistema}.ts     ← V5 shared types/rules + sample "system" .docx with anchors (jszip fill)
  components/
    Navbar, Hero, Seguros, ComoFunciona, Diferenciais, Depoimentos, Footer
    CotacaoForm                        ← Home quotation (H1) → Doc Gen proposal + embedded signing
    EmbedShell / SigningEmbed          ← Plain navy-bordered modal; Docusign JS signing (focused/default)
    WhatsAppJourney                    ← C4: plan → phone → WhatsApp delivery → status trail
    MaestroModal                       ← Embeds workflow instance_url in iframe
    WebFormEmbed                       ← Embeds Web Form via DocuSign JS loader
    WebFormJourney                     ← "Resgate/Portabilidade" Web Form demo
    JourneyForm                        ← Route journey form (inputs → Maestro trigger)
    StatusTimeline                     ← Workflow step display
    AgreementSearch                    ← Navigator search + display
    DocusignEmbedModal                 ← eSignature Focused View modal
  context/
    AuthContext.tsx                    ← Session (cliente/vendedor), demo profile persistence
  types/
    demo.ts                            ← DemoProfile, Journey, MaestroTriggerRequest, etc.
    docusign-esign.d.ts                ← Type stubs (docusign-esign v8)
  
  .eslintrc.json                       ← next/core-web-vitals
  
  netlify.toml                         ← Build config + env var hints
```

## DocuSign Integration

### Demo Behavior
- **No env vars set?** All routes return `{demo:true}` with mock data (workflow IDs, envelopes, etc.)
- **Env vars set but no JWT consent?** Route returns `{error, consentUrl}` (401 status) → user redirects to DocuSign OAuth
- **Consent granted?** Full API access

### Key Endpoints
| Route | Method | Purpose | Returns |
|-------|--------|---------|---------|
| `/api/docusign/maestro` | POST | Trigger workflow by ID or journey slug | `{instanceId, embeddedUrl, demo?}` or `{error, consentUrl}` (401) |
| `/api/docusign/maestro/instances` | GET | Poll workflow instance status | `{instances: [{id, status, lastStep, ...}]}` |
| `/api/docusign/webforms/instance` | POST | Create Web Form instance + render token | `{id, url, instanceToken}` |
| `/api/docusign/envelopes` | GET | List envelopes with optional filter | `{envelopes: [{id, status, recipients, ...}]}` |
| `/api/docusign/agreements` | GET | Navigator search (AI insights, expiry dates) | `{agreements: [{id, type, parties, provisions, ...}]}` |
| `/api/docusign/consent` | GET | JWT consent URL | Redirect or `{consentUrl}` |

### Core Modules (`src/lib/docusign/`)
- **auth.ts**: JWT token cache (renewed 5 min before expiry), `ConsentRequiredError` for 401 handling
- **maestro.ts**: Workflow instance creation + polling
- **webforms.ts**: Form instance creation + token refresh
- **esign.ts**: Envelope CRUD + signing ceremonies
- **navigator.ts**: Agreement search, filtering, custom fields
- **demo-data.ts**: Mock responses for demo account "Fontara Financial" (ec21792a-93fd-42e6-b819-8ae005bf5023)

### Journey Catalog (`src/lib/journeys.ts`)
```typescript
// Add a new POP = add one entry with workflow IDs (empty IDs = demo mode)
export const JOURNEYS: Journey[] = [
  { slug: 'proposta', popCode: 'POP-VP-001', title: '...', 
    workflowId: 'xyz', embeddedWorkflowId: 'abc', ... },
  { slug: 'resgate-portabilidade', popCode: 'POP-VP-014', 
    formId: 'b5a06678-688d-4243-952f-f0dccb9a19c7', ... },
  // Add more...
]
```

## Authentication & Demo Profile
- **Mock login**: `AuthContext` supports `cliente` / `vendedor` personas
- **localStorage**: `fontara_demo_profile` stores DemoProfile (PF/PJ, reps, witnesses)
- **Session tracking**: `fontara_session` holds active login (persona + email)
- **Default profile**: João Silva (CPF valid) + mock company "Padaria Bom Pão" (CNPJ valid)

## Environment Variables
See `.env.local.example`:
```
DOCUSIGN_INTEGRATION_KEY=...
DOCUSIGN_USER_ID=...
DOCUSIGN_ACCOUNT_ID=...
DOCUSIGN_PRIVATE_KEY="-----BEGIN RSA PRIVATE KEY-----\n...\n-----END RSA PRIVATE KEY-----"
DOCUSIGN_BASE_PATH=https://demo.docusign.net/restapi        # or prod
DOCUSIGN_AUTH_SERVER=account-d.docusign.com                 # or account.docusign.com
DOCUSIGN_MAESTRO_BASE_URL=https://api-d.docusign.com/v1
DOCUSIGN_WEBFORMS_BASE_URL=https://apps-d.docusign.com/api/webforms/v1.1
DOCUSIGN_NAVIGATOR_BASE_URL=https://api-d.docusign.com/v1
DOCUSIGN_MAESTRO_WORKFLOW_ID=...                            # (optional; can override via journey)
DOCUSIGN_SCOPES=signature impersonation aow_manage webforms_read webforms_instance_read ...
DOCUSIGN_CONSENT_REDIRECT_URI=https://fontaraseguros.netlify.app/
```

## Knowledge Base
**→ `/docs/HANDOFF.md`** — Project state for resuming work (start here).
**→ DocuSign Demo Playbook (global skill `docusign-demo-playbook`)** — `~/.claude/skills/docusign-demo-playbook/PLAYBOOK.md`: reusable patterns (product map, navigation, API recipes, gotchas). Hooks inject its index at session start and ask once per session to append dated learnings. Never put client IDs/secrets there; those go in `docs/demos/` and `docs/HANDOFF.md`.

## Commands
```bash
npm install
npm run dev      # http://localhost:3000 (do NOT run build while dev is running — shared .next)
npm run build
npm run lint     # Uses .eslintrc.json (next/core-web-vitals)
```

## Netlify Deploy
- `netlify.toml` configured for Next.js (via `@netlify/plugin-nextjs`)
- Set env vars in Netlify Dashboard → Site Settings → Environment Variables
- No manual serverless functions needed (next/api routes auto-deployed)

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
