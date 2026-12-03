# D4: Verificação de Poderes (Agreement Desk + agente próprio)

> Complementa a D3 ([gestao-procuracoes.md](gestao-procuracoes.md)). Conta "Fontara Financial" (`ec21792a-…`), ambiente developer.
> Ativos: [`assets/poderes/`](assets/poderes/).

## História
Chega ao jurídico um documento de terceiros (contrato de câmbio, CCB, termo de acordo) para a Fontara assinar.
A pergunta é **quem tem poderes** para assinar pela empresa. Poderes não são o mesmo que procuração: o poder pode vir do estatuto (diretoria) ou de uma procuração vigente.
1. O solicitante abre um pedido **"Assinatura com poderes"** no Agreement Desk e anexa o documento.
2. O workflow aciona o agente **Fontara Verificador de Poderes**, que:
   - lê o documento;
   - identifica o poder necessário;
   - consulta a Política de Representação e a matriz de alçadas (knowledge);
   - busca no Agreement Manager as procurações vigentes (as da D3);
   - posta no feed do pedido quem deve assinar, com fundamento, alertas e checklist.
3. O analista lê a mensagem e **envia manualmente** para assinatura.

## Estado na conta (03/12/2026)
| Item | Estado |
|---|---|
| Tipo de solicitação "Assinatura com poderes" | Ativo. Formulário `ac4b5c2a-9bbd-412a-b818-451410cf923b`. Campos: Documento a ser assinado (anexo, obrigatório), Poderes – Empresa signatária (lista), Party (padrão), Poderes – Tipo de ato (lista com 8 tipos + "Não sei: o agente identifica"), Poderes – Valor do ato (número), Poderes – Regional (lista), Poderes – Observações (texto longo). Os campos "Poderes – …" são novos |
| Status | Reaproveita **"Pronto para Assinatura"**, que já existia; nenhum status foi criado |
| Agente "Fontara Verificador de Poderes" | **Publicado**. Id `fontara_verificador_de_poderes_1796303937532`. Início: chat + workflow. Tools: Manage Requests, Find Agreements, Party Insights, Review Documents (sem Send Envelopes). Knowledge: `Politica_Representacao_Alcadas_Fontara.pdf` + `alcadas_procuracoes.csv`. Outputs: PoderNecessario, Signatarios, Fundamento, Alerta. Instruções em [`assets/poderes/agente_verificador_poderes.md`](assets/poderes/agente_verificador_poderes.md) |
| Teste do agente (chat) | Caso 5 (acordo judicial de R$ 320 mil, Seguros, Sudeste) → Beatriz Moraes Antunes, PRC-2026-0100, limite R$ 500 mil, término 10/01/2027, e-mail `+proc-0100` = **igual ao gabarito** |
| Workflow "Fontara – Verificação de Poderes (Agreement Desk)" | `97dd2307-ac42-4fe2-8914-b5bc6887c801`. Início: Request is submitted + Request Type = Assinatura com poderes → **Execute AI Agent** (prompt com Request ID, título e os campos do formulário "(Option text)"). Instâncias: "Poderes <Request System ID>". **Publicado em 03/12/2026** (ativo). Etapa 2 nova, **"Postar instruções no pedido"** (Send Message from a Request → e-mail de quem abriu o pedido, assunto "Verificação de poderes: quem deve assinar", corpo com os outputs PoderNecessario, Signatarios, Fundamento e Alerta + IDV + checklist): salva, **publicação pendente** (declaração do usuário) |
| Workflow v3 (publicado 03/12) | Etapas: 1 Execute AI Agent (prompt curto: "Pedido <Request ID>. Leia o anexo e busque procurações com Find Agreements antes de usar a matriz. Preencha só os outputs." — limite de 200 caracteres, as variáveis contam) → 2 Postar instruções no pedido (Send Message from a Request) → 3 **Status: Pronto para Assinatura** (Change Request Status). Atenção: a etapa 3 é incondicional; no caso 4 (Jurídico Central) o status também muda, ao contrário do que dizem as instruções do agente |
| **Teste v3, casos 3 e 4 (REQ-0110, REQ-0111): OK** | 03/12 ~17:56. Caso 3: Bancária; Daniela Ribeiro Fontes `+proc-0102` + Ricardo Almeida Prado `+seg-cfo` (conjunta); PRC-2026-0102, limite R$ 50 mi, vence 12/12 → alerta de renovação. Caso 4: Sinistros e salvados; "Encaminhar ao Jurídico Central … não enviar"; fundamento Política itens 4 e 6.1. Ambos iguais ao gabarito. No caso 4 o status virou "Pronto para Assinatura" (etapa incondicional) → v4 |
| Workflow v4 (**publicado 03/12; validado no caso 4, REQ-0112** → status "Revisão Juridica") | Etapa 3 vira **regra de ramificação**: "Pode enviar" (Signatarios não contém "Central") → Status Pronto para Assinatura; "Nenhuma condição atendida" → Status **Revisão Juridica** (status já existente). O ramo "senão" não pode ser desligado e precisa de etapa |
| Party do formulário | O campo Party aceita texto livre (ex.: "Banco Litoral S.A.", que não existia no Party Hub) |
| **Teste v3 (REQ-0109, caso 5): OK** | 03/12 17:51, ~50 s. Mensagem no feed: Judicial; **Beatriz Moraes Antunes `+proc-0100`, PRC-2026-0100, assina sozinha**; divergência Administrativa × judicial apontada; IDV e checklist. Status **Pronto para Assinatura**. Igual ao gabarito. Pendente: casos 1–4 |
| Teste no workflow v2 (REQ-0108, caso 5) | 03/12 15:39: publicado (v2.0.0) e testado. **A mensagem aparece no feed** (e-mail do Workflow Builder com poder, signatários, fundamento, alertas, IDV e checklist). Poder Judicial e divergência corretos, **mas o signatário veio errado** (Marina Couto Rezende pela matriz, em vez de Beatriz/PRC-2026-0100) e o **status ficou "New"**. Monitor: conversa "JSON Only Single Task", 4 ações em 22 s, uma única busca no Agreement Manager com consulta longa, sem achar a PRC; "Request Object Id" chegou vazio. Correção proposta: etapa Change Request Status no workflow + prompt dizendo qual busca fazer |
| Teste no workflow (REQ-0107, caso 5) | 03/12: instância Completed em ~1 min; análise igual ao gabarito (Judicial, Beatriz, PRC-2026-0100, divergência apontada) e status "Pronto para Assinatura". **A mensagem não apareceu no pedido** → motivo da etapa 2. Refazer depois de publicar |

## Casos de teste (`assets/poderes/documentos/`, gabarito em `gabarito_poderes.csv`)
| # | Documento | Formulário | Esperado |
|---|---|---|---|
| 1 | Contrato de câmbio, Financial, R$ 3 mi | Câmbio e crédito / C-O/N | Pedro Augusto Moreira (PRC-2026-0111) + Gustavo Rocha Pires (conjunta) |
| 2 | CCB, Financial, R$ 12 mi | Câmbio e crédito / Sudeste | Sem procuração; Gustavo Rocha Pires + Eduardo Nogueira Lins; aprovação do Conselho |
| 3 | Cash management, Seguros, R$ 2 mi | "Não sei" / Nordeste | Daniela Ribeiro Fontes (PRC-2026-0102) + Ricardo Almeida Prado; **procuração vence em 12/12** |
| 4 | Salvado (DETRAN), Financial | Sinistros e salvados / Sul | Poder inexistente na Financial → Jurídico Central, não enviar |
| 5 | Acordo judicial, Seguros, R$ 320 mil | **Administrativa** (errado) / Sudeste | Divergência apontada; Beatriz Moraes Antunes (PRC-2026-0100), isolada |

Regenerar: `cd docs/demos/assets/poderes && uv run --with python-docx python build_poderes.py`.
Casos 1 e 2 dependem do PRC-0111: em 03/12 ~18h ele ainda tinha 0 de 13 campos custom (só datas), assim como o PRC-0106.

## Roteiro (~8 min)
1. Pedido "Assinatura com poderes" com o contrato de câmbio anexado.
2. O agente roda e a mensagem aparece no feed do pedido: Pedro (PRC-2026-0111) + diretor, com IDV.
3. O analista envia pelo pedido.
4. Caso 2: acima do limite, escala para diretoria + Conselho.
5. Caso 3: a procuração vence em 9 dias → ligação com a D3 (pedido "Procuração" de renovação, painel de vencimentos).

## Pegadinhas
- **Agent Studio, teste em chat:** depois de adicionar tools, abra uma **conversa nova** no painel Test; a conversa antiga continua sem as tools ("não tenho Find Agreements").
- **Nome do agente:** só letras, números e espaços (o travessão é recusado).
- **Lista de tools:** ao marcar uma, aparece um aviso no topo e a lista desce; um segundo clique por coordenada pegou "Send Envelopes". Confira os chips depois de "Add".
- **Formulário do Desk:** "Create '<nome>'" cria campo custom novo; o campo padrão "Party" já existe (não renomear).
- **Workflow:** "Execute AI Agent" pede o participante cujas permissões o agente usa (padrão: quem publicou) e um prompt (variáveis com "/"). Publicar exige declaração + "Authorize My Account" (feito pelo usuário).
- **`system_adesk_create_message` não posta no feed:** gera só um rascunho ("Drafting a message"). Quem posta é a etapa do workflow **Send Message from a Request**, montada com os Outputs do agente; o prompt manda o agente só preencher os outputs.
- **Prompt do Execute AI Agent tem limite de caracteres** ("Over character limit"): regras ficam nas Instructions do agente; no prompt, só os dados do pedido.
- **Sem condição Request Type**, o início "Request is submitted" dispararia para todos os pedidos da conta.
