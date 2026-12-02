# Caso de uso — Icatu: Termo de Adesão com branding por parceiro

> Específico deste caso de uso. Conhecimento genérico: playbook global `docusign-demo-playbook`.
> Portal: Fontara Seguros (vitrine de demos). Página: **`/adesao`** (atalhos: aba "Termo de Adesão" do `/canal`, card V5 do `/demo`, linha V5 do `/demo-map`).

## O que a Icatu pediu
1. **Termo de Adesão / Proposta, duas variações:**
   - **Documento do sistema da Icatu + tags por ancoragem:** o PDF chega pronto e a DocuSign posiciona assinatura e campos sozinha.
   - **Variação de cláusulas:** o documento muda conforme os dados ou regras de negócio, com modelo da própria DocuSign.
2. **Branding e múltiplos logos:** a assinatura adota cores e logo do parceiro do fluxo (exemplo citado: Cresol).
3. **Recebimento com IA** (captura e leitura de dados): **fora do escopo por ora**, por decisão de 02/12/2026.

## Peças na conta (Fontara Financial `ec21792a…`)
| Peça | Nome | ID | Estado |
|---|---|---|---|
| Brand | Icatu | `91a565bd-ba06-404f-986a-c6a4f30d20e7` | criada 02/12, com logo oficial (SVG do site da Icatu convertido para `public/brands/icatu.png`) |
| Brand | Fontara Seguros | `d7892dc7-b525-4633-a1c7-7d119eccb93a` | criada 02/12, com logo |
| Modelo de documento | Fontara - Termo de Adesão Previdência | `6b2b5927-3326-4f48-bfcd-32c9ee48841d` | publicado 02/12; 10 campos + 6 regras (PGBL, VGBL, regressivo, progressivo, menor, cobertura) |
| Modelo de envelope | Fontara - Termo de Adesao Previdencia (portal) | `4555f2f2-ee91-40ad-a9a8-ab88a056d031` | criado 02/12; em `ADESAO_MODELO_TEMPLATE_ID` |

Cores das brands (em `scripts/ensure-brands.mjs` e `src/lib/docusign/brands.ts`):
- Icatu: cabeçalho branco/`#1c3157`, botão `#5db847`.
- Fontara Seguros: cabeçalho branco/`#0f2044`, botão `#f59e0b`.

## Validado em rascunho (02/12/2026)
- **Canais aceitos pela conta:** e-mail, SMS, WhatsApp, e-mail + SMS e e-mail + WhatsApp (via `additionalNotifications`). Todos combinam com **SMS Auth** (Phone Authentication) e com **IDV** (DocuSign ID Verification), ambos via `identityVerification`, inclusive no modo embarcado.
- **Âncoras:**
  - a ausente não gera tab; o responsável legal sem `/ass_resp/` é retirado do envelope antes do envio;
  - uma única definição de `/rub_titular/` põe rubrica nas duas páginas;
  - o `brandId` fica gravado no envelope.

- **Variação B (modelo):** rascunhos via `compositeTemplates` + `docGenFormFields` conferidos no PDF combinado em PGBL/Regressivo/sem menor/sem cobertura e VGBL/Progressivo/menor/cobertura. As cláusulas certas entram, e o responsável legal só recebe assinatura quando o bloco de menor entra.

## Roteiro (≈ 15 min)
1. **Marca (2 min).** Na `/adesao`, mostre as duas marcas lidas da DocuSign e a prévia com logo e cores. Fala: *a marca é escolhida por envelope, via API; cada parceiro tem a sua brand, sem conta nova*.
2. **Documento do sistema (5 min).**
   - Baixe o "termo de exemplo (.docx editável)": é o documento "do sistema", com as âncoras visíveis em cinza claro. Dá para editar no Word ou no Google Docs e subir de volta (PDF ou .docx).
   - Envie com a Icatu, canal "Assinar agora". O painel lista as âncoras encontradas e a página de cada uma.
   - Marque "Proponente menor" para o responsável legal entrar sozinho. Depois apague `/ass_titular/` do .docx e envie, para mostrar o bloqueio.
3. **Cláusulas (4 min).** Na aba "Modelo DocuSign", troque PGBL ⇄ VGBL, o regime e "menor": a lista de cláusulas muda. Envie e abra o modelo no editor de *Modelos de documentos*. Fala: *o jurídico muda o texto e publica, sem deploy*.
4. **Canais e autenticação (3 min).** Troque para Fontara Seguros, canal SMS ou WhatsApp + "Código por SMS" (ou "Verificação de identidade", que pede foto do documento), e envie para o celular do apresentador. A trilha de status avança na tela.
5. **Para a TI (1 min).** Abra o ícone `{ }` no painel: cada chamada à API (POST envelopes com `brandId`, tabs por âncora, `identityVerification`, `deliveryMethod`).

## Pendências
- [ ] Trocar o termo de exemplo pelo real da Icatu, quando chegar. Basta incluir as âncoras no gerador deles.

## Termo de exemplo "do sistema"
- Fonte única: `docs/demos/assets/build_termo_sistema.py`, que gera `doc-gen/Termo_Adesao_Sistema.docx` e o embute em `src/lib/adesao/termoSistemaDocx.ts`. O portal preenche os `{{campos}}` e tira o bloco do responsável quando não há menor (`src/lib/adesao/termoSistema.ts`).
- A página 2 começa nas Declarações (quebra de página fixa). Sem ela, a conversão de .docx da DocuSign pagina diferente e a assinatura caía na virada de página.
- [ ] Envio real por canal (com autorização): conferir a trilha de status e o SMS Auth no celular.
