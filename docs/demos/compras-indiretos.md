# Compras Indiretos: novo contrato pedido por e-mail → minuta padrão automatizada

> Demo fora do portal, sem número na sequência de demos. Conta "Fontara Financial" (`ec21792a-93fd-42e6-b819-8ae005bf5023`), ambiente developer.
> Público: Diogo, Diretor de Compras de Indiretos. Ativos: [`assets/compras/`](assets/compras/).

## A dor (palavras do cliente)
- Pedir contrato ao Jurídico pelo **Projuris** é complexo; o time de Compras "se perde nos prazos" depois que os Bids acabam.
- Querem **visibilidade** dos contratos ativos, vigências e prazos.
- Com **minuta padrão**, Compras poderia emitir os contratos sozinho logo depois da negociação.
- O ideal: abrir a requisição com **um simples e-mail**, como já fazem com os contratos automatizados por robô.

**Mensagem central:** "Vocês continuam mandando um e-mail. A DocuSign transforma o e-mail em pedido, um agente faz a triagem, Compras aprova e a minuta padrão sai pronta para assinatura. O Jurídico só entra quando o fornecedor exige a minuta dele."

## Resumo: o que faz e o que aciona cada caminho
**O que faz:** o comprador manda um e-mail (corpo + anexos opcionais) para o endereço do Agreement Desk. O pedido nasce sozinho, um agente faz a triagem, Compras aprova e, quando cabe a minuta padrão, o contrato é gerado e enviado para assinatura do fornecedor e do Diretor de Compras. O Jurídico só entra na exceção.

| Gatilho | Quem decide | Resultado |
|---|---|---|
| E-mail para `fontara-financial@mail31.demo.docusign.net` | Agreement Desk | Pedido "General Request" (Externo) → workflow começa (status Analise, dono, SLA de 2 dias) |
| Pedido de **contrato novo** sem minuta do fornecedor (só proposta, só corpo do e-mail ou "nosso modelo"), **mesmo incompleto** | Agente de triagem → `ModeloContrato = Modelo Fontara` | Agente de dados → aprovação do Gestor → minuta padrão gerada |
| Valor total **acima de R$ 1 mi** ou **não informado** | Agente → `FaixaValor = Acima de R$ 1 mi` | 2ª aprovação, do Diretor de Compras |
| Há **e-mail válido** do representante do fornecedor (contém "@") | Regra do workflow | Envelope: fornecedor (1º) → Diretor (2º) → status "Assinado" |
| **Sem e-mail** do representante | Regra do workflow | Minuta fica no pedido, comprador recebe "faltam dados", status "In Progress", **nenhum envelope** |
| O comprador diz que o **fornecedor exige a minuta dele** / pede "usar a minuta do fornecedor" | Agente → `Modelo fornecedor` | Status "Revisão Juridica", mensagem sobre o playbook (AI-Assisted Review, só na fala), aprovação do Jurídico; nada é gerado |
| **Não é contrato novo** (renovação, aditivo, dúvida, anexo sem relação) | Agente → `Outro` | Só a triagem no feed; pedido fica em "Analise" (comportamento anterior) |

Dados faltando nunca travam: viram "A definir" na minuta e aparecem em Alertas no feed. Regras de negócio na política (`assets/compras/knowledge/Politica_Contratacao_Indiretos.docx`, conhecimento do agente): mudar a política muda a triagem sem mexer no workflow.

## Como funciona (workflow "Fontara Financial - Requisições por Email", `d2b3df0d`)
```
E-mail p/ fontara-financial@mail31.demo.docusign.net
  → Agreement Desk cria o pedido (General Request: descrição = corpo do e-mail, anexos)
  → Workflow (início: pedido enviado, tipo General Request)
     1 Status "Analise" · 2 Atribui responsável · 3 SLA
     4 Agente "Fontara Triagem Compras"  → ModeloContrato, FaixaValor, RepFornecedorNome/Email, Resumo
     5 Feed do pedido: resultado da triagem (mensagem ao solicitante)
     6 Qual modelo de contrato?
        ├─ "Modelo Fontara"   → 7 Agente "Fontara Dados Contrato" (Contratada, Objeto, ValorTotal, CondicoesComerciais, Vigencia)
        │                       8 Aprovação do Gestor de Compras
        │                       9 Alçada: FaixaValor contém "Acima"? → 10 Aprovação do Diretor de Compras | 11 mantém status
        │                      12 Gera minuta padrão (modelo de documento), mesmo com dados faltando ("A definir")
        │                      13 Tem e-mail do fornecedor? (RepFornecedorEmail contém "@")
        │                          ├─ sim → Status "Aguardando Assinatura" → Assinatura: fornecedor + Diretor → Status "Assinado"
        │                          └─ não → Feed: "minuta gerada, faltam dados" (pede representante e e-mail) → Status "In Progress"
        ├─ "Modelo fornecedor" → Status "Revisão Juridica" → Feed: vai ao Jurídico (playbook) → Aprovação do Jurídico
        └─ outros pedidos      → mantém status "Analise" (comportamento anterior para pedidos que não são de Compras)
```

## Roteiro (~15 min)
| # | Tela | O que mostrar | O que falar |
|---|---|---|---|
| 1 | Slide/fala | A dor do Diogo (Projuris, prazos, sem padrão) | "Hoje o Bid acaba e o contrato começa uma corrida de obstáculos." |
| 2 | Gmail | Enviar o **e-mail 1** (limpeza, CD Cajamar, R$ 280 mil, proposta em PDF anexa) para o endereço do Desk | "O comprador não muda nada: é o mesmo e-mail de sempre." |
| 3 | Acordos → Solicitações | O pedido REQ-NNNN aparece com SLA, responsável e status "Analise" | "Cada e-mail vira um pedido rastreável, com prazo e dono." |
| 4 | Automações → Agentes → Monitor | A execução do **Fontara Triagem Compras**: leu e-mail e anexo, aplicou a política e buscou contratos do fornecedor | "O agente faz a triagem que hoje alguém faz lendo e-mail: qual modelo, qual alçada, quem assina, se já existe contrato." |
| 5 | Pedido → feed | Mensagem "Triagem automática…" com modelo, faixa, signatário e resumo (alerta: a Limpa Bem já tem contrato ativo na Sede) | "O comprador recebe o resultado no próprio pedido." |
| 6 | Pedido → aprovação | Gestor de Compras aprova no Desk | "Aprovação de Compras sem sair do fluxo, com trilha de auditoria." |
| 7 | Envelope | Minuta padrão Fontara gerada sozinha (quadro-resumo preenchido) → fornecedor e Diretor assinam | "Do e-mail ao contrato para assinatura sem abrir ticket no Projuris e sem copiar e colar." |
| 8 | Pedido | Status "Assinado"; contrato vai para o Agreement Manager | "O contrato assinado já entra no repositório com vigência e valor extraídos por IA." |
| 9 | Gmail → Desk | **E-mail 2** (segurança, R$ 1,4 mi): mostra a 2ª aprovação, do Diretor (alçada) | "A alçada é regra de negócio no workflow, não lembrança de alguém." |
| 10 | Gmail → Desk | **E-mail 3** (manutenção, minuta do fornecedor .docx): status "Revisão Juridica" + aprovação do Jurídico | "Quando o fornecedor exige a minuta dele, o Jurídico entra, e com o playbook de Compras Indiretos (AI-Assisted Review) ele vê na hora os desvios e as cláusulas alternativas. O Jurídico só vê exceção." *(só na fala, não demonstrar)* |
| 11 | Agreement Manager / Iris | "Quais contratos de indiretos vencem nos próximos 90 dias?" | "Visibilidade de vigências e renovações a partir do mesmo repositório." |
| 12 | Fechamento | Próximos passos | Renovação com a mesma minuta (aditivo automático), piloto com uma categoria (ex.: facilities), integração com o sistema de compras. |

**Dica de tempo:** o agente leva de 20 s a 1 min. Envie o e-mail 1 **antes** de começar a falar (passo 1) para o pedido já estar triado no passo 3. Deixe o e-mail 2 e o 3 já processados antes da reunião.

### Perguntas prováveis do Diogo
- *"E se o e-mail vier incompleto?"* O agente preenche "A definir" e lista o que falta no feed. O Gestor não aprova até completar.
- *"Quem altera a minuta?"* O Jurídico, no editor de Modelos de documentos (sem TI). Todo contrato novo já sai na versão publicada.
- *"Dá para mudar a alçada?"* Sim: a regra fica no workflow, e dá para evoluir para uma planilha de alçadas (lookup), como na demo de procurações.
- *"E o Projuris?"* O Desk vira a porta de entrada de Compras. O Projuris pode receber o contrato assinado por integração, se for preciso.
- *"Renovação?"* Mesma lógica: o Agreement Manager sabe o vencimento, e um e-mail ou alerta abre o pedido de aditivo com a minuta padrão.

### Plano B
Se o e-mail atrasar, abra um pedido já processado (REQ dos testes) e conte a história a partir do feed. O Monitor do agente mantém o histórico das execuções.

## Estado na conta (03/12/2026)
| Item | ID / estado |
|---|---|
| Workflow "Fontara Financial - Requisições por Email" | `d2b3df0d-7885-437c-8547-e42cd5a0f427`: **publicado em 03/12/2026 (última versão ~23h40), 22 etapas**. Nome das instâncias: "ID da instância - Solicitar ID". Teste ponta a ponta pendente |
| Agente "Fontara Triagem Compras" | publicado. Tools: Gerenciar solicitações, Encontrar acordos, Analisar documentos. Knowledge: política. 5 saídas |
| Agente "Fontara Dados Contrato" | publicado. Tools: Gerenciar solicitações, Analisar documentos. 5 saídas |
| Modelo de documento "Fontara – Contrato Compras Indiretos (minuta padrão)" | `cb21ee58-379f-4c21-a8fd-a5ac0af0f484`, publicado, tipo "Acordo de Prestação de Serviços". 7 campos + Signatario 1 (fornecedor) / 2 (Fontara) |
| Modelo de documento v1 (não usado) | `7e6e68e8-795b-4418-8b07-ee6067fcfd23` "Fontara – Contrato de Prestação de Serviços (Compras Indiretos)", com 13 campos, descartado pelo limite de saídas. **Pode ser apagado** |
| Aprovadores | Todos = "Arthur Puccinelli" (+IAM), para aprovar sem trocar de conta (o usuário trocou o do Gestor em 03/12) |
| Signatário Fontara | "Diretor de Compras Indiretos", `arthurdocusign+diretorcompras@gmail.com` (entrada manual) |
| Status do Desk usados | Analise, Aguardando Assinatura, Assinado, Revisao Juridica (já existiam) |

## Dados incompletos (03/12, decisão do usuário)
- O fluxo **não trava** por falta de informação. Os dados podem vir só no corpo do e-mail (anexo é opcional).
- Faltou algo → "A definir" só no trecho que falta da minuta. Pedido de contrato incompleto continua "Modelo Fontara" ("Outro" é só para o que não é contrato novo).
- Sem valor → alçada mais rigorosa ("Acima de R$ 1 mi": Gestor + Diretor).
- Sem e-mail válido do representante → a minuta é gerada e fica no pedido, mas **não vai para assinatura**; o comprador recebe "faltam dados" e o pedido fica "In Progress". O analista envia pelo Desk depois de completar.
- Teste: `assets/compras/emails/04_incompleto_so_corpo.txt` (só corpo, sem representante, sem valor).
- Fala na demo: "o fluxo não trava: gera a minuta com o que tem e pede o que falta".

## Decisões e pegadinhas desta montagem
- **Agent Studio: no máximo 5 saídas por agente.** Por isso há dois agentes (triagem e dados da minuta) e o modelo tem campos compostos (Contratada = razão social + CNPJ; CondicoesComerciais = pagamento + reajuste; Vigencia = "início a fim").
- Prompt da etapa Execute AI Agent: "Pedido <ID do sistema> - titulo <Título da solicitação>. Siga as instrucoes." O limite de 200 caracteres cortou a versão longa.
- A regra de várias ramificações só aceita "igual a": o agente precisa devolver exatamente "Modelo Fontara" ou "Modelo fornecedor". A regra simples (alçada) aceita "Contém".
- Copiar e colar etapas **apagou variáveis do início** (Request Submitter ficou como "A variável foi excluída", e um chip do corpo da mensagem virou "/"). A correção foi a do playbook: abrir o início, passar pelos 3 passos, editar e concluir a condição do tipo de solicitação e aplicar. Depois disso as variáveis voltaram com nomes em português ("Solicitante", "Solicitar ID do sistema", "Título da solicitação").
- O NumeroPedido da minuta e os prompts dos agentes usam "Solicitar ID" (REQ-NNNN). (Até 03/12 ~23h10 a minuta recebia o GUID do pedido; trocado e publicado às 23h15.)
- **Falha na publicação ("Você está perdendo informações importantes", 03/12):** variáveis do início continuaram sumindo a cada salvamento ("Título da solicitação" nos prompts, "Solicitante" nos destinatários das mensagens, uma variável antiga no nome das instâncias), e o chip "Resumo" no fim do corpo virou "/". Correção: prompts só com "Solicitar ID"; destinatário das mensagens = **Informações do participante → email Remetente da solicitação** (estável); nome das instâncias = "ID da instância - Solicitar ID"; "Resumo:" antes do chip. Confira os destinatários e prompts antes de cada publicação. Na 2ª tentativa, a etapa original "Atribui responsável" também perdeu o proprietário (só aceita usuário licenciado fixo): agora é Arthur Puccinelli (+IAM).
- O e-mail de teste do fornecedor usa domínios `.example`. Para o teste real, troque o representante no e-mail por um alias seu (`arthurdocusign+fornecedor@gmail.com`).
- Este workflow recebe **todos** os General Requests da conta (outros usuários também). Pedidos que não são de Compras caem no ramo "outros" e mantêm o comportamento de antes.

## Teste ponta a ponta
**03/12, e-mail 1 (REQ-0113):** e-mail → pedido → workflow (~25 s) → triagem correta (Modelo Fontara, Ate R$ 1 mi, Carla Mendes) → mensagem no feed → aprovação → minuta gerada (7 campos corretos) → envelope `d9b92017-a6bb-87c9-818b-ddb0c9ca030f` enviado (Carla ordem 1, Diretor ordem 2). Obs.: o status "Waiting for Signature" no pedido vem de outro workflow da conta (Salesforce IAM, "Envelope Sent"). Pendente: assinaturas do REQ-0113 e status "Assinado".
**REQ-0114** (texto genérico + recibo de pagamento anexo): agente classificou "Outro" e apontou o anexo errado; nada gerado. Bom exemplo de "não gera contrato sem informação".
**REQ-0115** ("Favor usar a minuta do fornecedor" + proposta PDF): "Modelo fornecedor" → Revisão Juridica → mensagem do playbook → aprovação do Jurídico; dados faltantes como "A definir", sem inventar.
**Pendente:** e-mail 04 (incompleto, modelo Fontara: minuta com "A definir", 2 aprovações, "faltam dados", nenhum envelope) e e-mail 2 (acima de R$ 1 mi).

### Roteiro original do teste
1. ~~Publicar o workflow~~ (feito 03/12).
2. Enviar os e-mails de `assets/compras/emails/` (trocando o e-mail do representante por um alias), com os anexos de `emails/anexos/`.
3. Conferir: instância `Completed`/em andamento, Monitor dos agentes, feed do pedido, aprovações, envelope (`listRecipients include_tabs`) e status final.
4. Opcional: subir `assets/compras/existente/Contrato_LimpaBem_Sede_2025.pdf` no Agreement Manager para o alerta de duplicidade.
