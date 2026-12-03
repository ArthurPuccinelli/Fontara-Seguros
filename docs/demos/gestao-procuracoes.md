# D3: Gestão de Procurações (100% na plataforma DocuSign)

> Demo fora do portal. Conta "Fontara Financial" (`ec21792a-93fd-42e6-b819-8ae005bf5023`), ambiente developer.
> Plano completo e decisões: este arquivo. Ativos: [`assets/procuracoes/`](assets/procuracoes/).

## História
O jurídico de um grupo financeiro (Fontara Seguros, Fontara Financial, Fontara Capital) emite procurações corporativas
para funcionários, corretores e advogados. Hoje: pedido por e-mail, consulta manual ao estatuto para saber quem assina,
Word montado à mão, vencimentos numa planilha.

**Com DocuSign IAM:** Agreement Desk (fila) → Workflow Builder (Web Form) → **Lookup table** (quem outorga, quem revisa,
prazo, limite) → **Modelo de documento** com cláusulas por tipo de poder → **assinatura eletrônica simples + IDV** →
**Agreement Manager** com tipo "Procuração Corporativa", extrações customizadas e painel de vencimentos.
Agents ficam para a fase 2 (triagem de pedidos por e-mail, renovação/revogação).

## Decisões
- Procurações corporativas; casos financeiros alternativos: contas e câmbio, crédito e garantias, voto em assembleias
  (B3), regulatório (SUSEP/Bacen/CVM), sinistros e salvados (DETRAN).
- Entrada pelo Agreement Desk (Acordos → Solicitações), que dispara o workflow ("From an Agreement Desk request").
- Assinatura simples + IDV (sem IdRC/AES por enquanto).
- Três empresas do grupo para dar variedade ao Agreement Manager. Sem legado: o painel é populado pelo próprio workflow.
- **Só adições na conta:** nada existente é alterado (tipos, campos, workflows, modelos, brands).

## Ativos locais
| Arquivo | O que é |
|---|---|
| `assets/procuracoes/dados.py` | Grupo fictício, poderes por tipo, matriz de alçadas (diretores, revisores, prazos) |
| `assets/procuracoes/build_procuracao.py` | Gera modelo .docx, lookups e amostras (`uv run --with python-docx python build_procuracao.py`) |
| `modelo/Procuracao_Corporativa_Fontara.docx` | Base do Modelo de documento: quadro-resumo com rótulos fixos + 8 blocos de poderes (1 regra por bloco) + 2 opções de substabelecimento |
| `lookup/alcadas_procuracoes.csv` | Lookup 1: Empresa × TipoProcuracao × Regional × FaixaAlcada (192 linhas) → 10 saídas |
| `lookup/empresas_outorgantes.csv` | Lookup 2: Empresa → razão social, CNPJ, sede, regulador, documento societário |
| `amostras/{train,test}/`, `amostras/gabarito.csv` | 10 + 6 procurações preenchidas e o gabarito para calibrar as extrações |
| `agm/gen_manifest.py`, `agm/agreement-manager-manifest.json` | Manifest do Docusign CLI (tipo + 13 campos) |
| `agm/check_colisoes.py` | Barra o upload se algum nome já existir no catálogo |
| `agm/snapshot-2026-12-02/` | Catálogo da conta antes do upload (12 tipos e 170 campos custom) |
| `agm/ingest-treino-2026-12-02.json` | IDs dos acordos de treino (para a limpeza) |

**Saídas da lookup 1 (limite de 10):** Outorgante1Nome/Email, Outorgante2Nome/Email, RevisorJuridicoNome/Email,
PrazoMaxMeses, LimiteValor, PermiteSubstabelecimento, BaseEstatutaria. Fallback: Jurídico Central (revisão manual).
**Regra da matriz:** outorgante 1 = diretor da área do poder; outorgante 2 = diretor regional (até R$ 500 mil), CFO
(até R$ 5 mi) ou presidente (acima). Combinações inválidas (ex.: Seguros + Câmbio) caem no fallback.
E-mails: aliases `arthurdocusign+<papel>@gmail.com`.

## Estado na conta
| Item | Estado |
|---|---|
| Tipo de solicitação Agreement Desk "Procuração" | `a9fe9959-0c3e-49d1-9623-b06be8a9bdf7`, ativo. Formulário de entrada com 11 campos (os do catálogo "Procuração – …" + Effective/Expiration Date) |
| Campos custom criados pelo formulário do Desk | "Procuração – Faixa de alçada" (lista de 3), "Procuração – E-mail do outorgado", "Procuração – Finalidade" |
| Docusign CLI | workspace `~/IGA/docusign-workspace`, projeto `gestao-procuracoes` (o `contratos-call-center` não foi tocado) |
| Tipo AM "Procuração Corporativa" + 13 campos | criados 02/12 via `ds agm upload`; diff do catálogo = só 14 adições |
| Base de procurações | **Decisão 03/12:** as 16 amostras ficam como base de procurações vigentes (painel e D4 [verificacao-poderes.md](verificacao-poderes.md)); nada será apagado. 03/12: a 16ª (PRC-0106, treino) estava em "Other" → tipo trocado na UI (a troca já reprocessa); PRC-0111 e PRC-0106 aguardando os campos custom |
| Painel "Gestão de Procurações e Poderes" (Insights) | **Criado 03/12.** Custom dashboard `1c1effce-a875-483a-86b4-3582edb26ae5` com 3 relatórios (filtro Agreement Type = Procuração Corporativa): "Procurações vencendo (próximos 6 meses)" (Expiration Date, segmento empresa), "Procurações por empresa e tipo", "Procurações por regional e tipo". Os campos custom "Procuração – …" aparecem como filtro/agrupamento no Insights. Barras "Empty" = amostras ainda sem extração (PRC-0106, PRC-0111) ou com campo faltando (PRC-0104: empresa) |
| Verificação 03/12 ~18h | **API (getAgreementDetails, 16 acordos):** todos no tipo `C_ProcuracaoCorporativa`; 13 com 13/13 campos e valores iguais ao gabarito; PRC-0100 12/13 (falta Tipo), PRC-0104 11/13 (faltam Cargo e Empresa outorgante), **PRC-0106 e PRC-0111 0/13** (só datas). **`ds agm test --run --no-global-checks`:** tipo 100%, datas 100%, demais campos 83% = 5 de 6 amostras com 100%; a única falha é a PRC-0111 (vazia, extração não rodou/terminou, não erro de leitura). Resultados em `~/IGA/docusign-workspace/gestao-procuracoes/agreement-manager/tests/2026-12-03T17-55-02-888Z-*.csv` |
| Amostras | 10 treino + 6 teste ingeridas (IDs em `agm/ingest-treino-2026-12-02.json`); processadas. **Teste oficial 03/12 (`ds agm test --run`): 83% no tipo e em cada campo = 5 de 6 amostras com 100% dos campos.** A de câmbio (PRC-0111) caiu em "Other"; descrição do tipo reforçada (lista os 8 tipos e diz que poderes de câmbio/crédito continuam sendo procuração), upload feito, e o tipo dessa amostra trocado na UI (reprocessando) |
| Workflow "Fontara – Emissão de Procuração (Agreement Desk)" | `0d8d4587-b514-4e41-8720-adc52a714937`, rascunho. Início: Agreement Desk "Request is submitted" + Request Type = Procuração → **Matriz de alçadas** (lookup 1, 4 chaves "Option text", 10 saídas com fallback) → **Dados da empresa outorgante** (lookup 2) |
| Modelo de documento "Fontara – Procuração Corporativa" | `907187cd-ad23-496d-a338-2ec536abe572`, rascunho, tipo de acordo "Procuração Corporativa". O **Editing Agent** (IA do editor) converteu os 35 marcadores `{{Campo}}` em campos de remetente (TipoProcuracao/Substabelecimento como lista) e criou Signatário 1/2 com assinatura + data. **Regras condicionais: manuais** (o agente diz que não consegue, e o arraste do campo para o "If" não funciona por automação) |
| Modelo de documento: regras | **Publicado.** Bloco "Poderes" (8 regras, `TipoProcuracao = <tipo>`) + bloco "Substabelecimento" (Permitido com reserva / Vedado). Preview testado: os 8 tipos mostram só o seu parágrafo e uma única cláusula de substabelecimento |
| Formulário do pedido | 12 campos: adicionado "Procuração – Substabelecimento" (lista Permitido com reserva / Vedado), porque o campo de lista do modelo só aceita lista do pedido (sem entrada manual) |
| Workflow: etapas (rascunho salvo 02/12) | 1 Matriz de alçadas → 2 Dados da empresa → 3 **Prepare Document Template** (21 campos mapeados, Substabelecimento ← lista do pedido) → 4 **Checagem de substabelecimento** (ramo "Diverge da matriz": pedido = Permitido com reserva E PermiteSubstabelecimento = Vedado) → 5 (só no ramo) **Create Approval Request** para o Jurídico Central (aprovador: usuário Arthur +IAM) → ramos mesclados → 6 **Assinatura dos diretores outorgantes** (Signatário 1/2 ← Outorgante1/2 Nome+Email da lookup, remota, e-mail) → 7 **Pedido do Desk: Assinado** |
| Revisão jurídica (decisão 02/12) | Só os 2 diretores assinam. O jurídico entra como **aprovação no Desk** (etapa 4 "Revisão jurídica da procuração", logo após o Prepare; aprovador: usuário Arthur +IAM). O modelo de documento continua na v1 publicada (as v3/v4 com um 3º signatário foram descartadas) |
| IDV | Modelo de envelope novo **"Fontara – Procuração (IDV diretores)"** (`3e708744-b83e-42c2-826a-f419b432a4b3`): papéis Signatário 1 e 2 com **Docusign ID Verification**. Ligado na etapa de assinatura em "Add message → Apply from an envelope template". O painel não mostra a IDV nos destinatários; **confirmar no 1º envelope de teste** (`listRecipients` → `identityVerification`). Assunto/mensagem do envelope agora vêm do modelo: ajustar se ficar "Complete com o Docusign: Procuracao_…" |
| Publicação | **Publicado em 02/12/2026.** Nome das instâncias: "Procuração <Request ID> – <Outorgado>" |
| Pendente | Teste ponta a ponta (3 casos, o usuário fará): conferir IDV no envelope, as 2 aprovações no Desk, o status "Assinado" e a extração no Agreement Manager. Opcionais: outorgado em CC, tela de confirmação |

**Pegadinhas desta montagem:**
- `ds agm upload` **desvincula** do tipo os campos que não estão no manifesto. O modelo de documento criado com o tipo "Procuração Corporativa" vinculou 21 campos próprios (NumeroProcuracao, RazaoSocial…): eles estão em `VINCULOS_MODELO` no `gen_manifest.py`. Rode sempre `--dry-run` e procure "field associations … will be removed".
- `ds agm reprocess --agreement-types` só pega o que já tem aquele tipo; documento classificado como "Other" precisa de troca de tipo individual (UI: Detalhes → lápis → Agreement type → Change).
- Reaplicar o início "From an Agreement Desk request" pode trazer só os campos de texto do pedido, e as listas somem ("Variable is deleted" nas lookups e no Prepare). Correção: recarregar sem salvar, abrir o início, passar pelos 3 passos, **editar e confirmar (Done) a condição Request Type** e aí aplicar. Assim as listas voltam, inclusive as novas.
- Na etapa de envio, Esc fecha o painel ("Discard changes?").
- Os valores-chave da lookup precisam ser idênticos ao texto das opções do formulário (por isso a coluna Empresa usa a razão social). Nas condições da lookup, escolha a variante **(Option text)** do campo; o auto-mapeamento usa uma variante sem sufixo.

## Pendências e riscos
- Workflow Builder não abre no navegador embutido (`@maestro/ui` falha); testar no Chrome.
- Confirmar no editor: etapa "Use Data from a Table", IDV na etapa de envio, etapas de atualização do pedido do Desk.
- Datas de vigência: se o workflow não calcular, o Web Form coleta início e término.
- Limpeza: apagar as amostras de treino/teste do Agreement Manager antes de semear o painel (IDs no JSON acima).
- Atos que exigem instrumento público ou ICP-Brasil ficam fora; dizer isso na demo.

## Roteiro (~12 min)
1. Painel "Gestão de Procurações" no Agreement Manager (vencimentos, quem tem poderes).
2. Agreement Desk → novo pedido "Procuração".
3. Web Form (empresa, outorgado, tipo, regional, faixa, vigência, substabelecimento).
4. Lookup table: "o jurídico atualiza a planilha, não o workflow" (192 regras em 1 etapa).
5. Envelope: revisor jurídico → 2 diretores certos, com IDV.
6. Desk concluído; procuração no Agreement Manager com os campos extraídos.
7. Iris: "quais procurações bancárias do Sudeste vencem em 90 dias?".
8. Gancho Agents (fase 2).
