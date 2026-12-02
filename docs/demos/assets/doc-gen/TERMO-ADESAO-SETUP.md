# Setup: modelo de documento "Fontara - Termo de Adesão Previdência" (V5, variação "Modelo DocuSign")

Estado em 02/12/2026: publicado. Modelo de documento `6b2b5927-3326-4f48-bfcd-32c9ee48841d`; modelo de envelope `4555f2f2-ee91-40ad-a9a8-ab88a056d031`.

**Como foi feito de verdade (mais rápido que o roteiro abaixo):**
- Campos e assinatura foram criados pelo **Agente de edição** (painel de IA do editor), com instruções em português: "substitua cada {{marcador}} por um campo de remetente…" e "insira Assinatura e Data da assinatura do Signatário 1 na seção 05".
  - Já existia na conta um campo `Produto` (Vida/Previdência), então o agente criou o novo como **"Produto (PGBL/VGBL)"**. O portal casa os campos ignorando o sufixo entre parênteses.
- **Regras:** o agente não cria. Foram 6 regras simples (uma por trecho, sem "Ou se"), feitas à mão: selecionar → Rule → arrastar o campo para "Se".
- **Assinatura do responsável:** a linha de assinatura com `/ass_resp/` e `/dt_resp/` foi digitada **dentro** do conteúdo "Então" da regra Menor, pelo editor da regra (⋮ do bloco → Editar). Fora do bloco, ela apareceria sempre.

Base: `Termo_Adesao_Previdencia_Fontara.docx`, gerado por `../build_termo_adesao.py` (`uv run --with python-docx python build_termo_adesao.py`).
O padrão é o mesmo do C5 (`ALTERACAO-BENEFICIARIOS-SETUP.md`).

## 1. Modelo de documento (Modelos → Modelos de documentos → + Criar novo)
1. Faça upload do .docx e **redigite o nome**: "Fontara — Termo de Adesão Previdência".
2. **Campos de Remetente:** use **+ → Campo** sobre cada marcador `{{...}}` e apague o marcador. O nome do campo é o label que a API usa.
   - Texto: `Protocolo`, `Data`, `Nome` (2x), `CPF`, `Contribuicao`, `ResponsavelLegal`.
   - Lista suspensa:
     - `Produto` = `PGBL; VGBL;`
     - `Regime` = `Regressivo; Progressivo;`
     - `Menor` = `Sim; Não;`
     - `Cobertura` = `Sim; Não;`
3. **Regras:** selecione o trecho abaixo de cada etiqueta `[REGRA …]` e clique no botão flutuante **Rule**. Apague as etiquetas depois.
   - "Produto": Se `Produto` = `PGBL` → Tributação do PGBL. **Ou se** `Produto` = `VGBL` → Tributação do VGBL.
   - "Regime": Se `Regime` = `Regressivo` → regressivo. **Ou se** `Regime` = `Progressivo` → progressivo.
   - "Menor": Se `Menor` = `Sim` → bloco inteiro do responsável legal. O bloco **inclui** a linha de assinatura com as âncoras brancas `/ass_resp/` e `/dt_resp/`.
   - "Cobertura": Se `Cobertura` = `Sim` → cláusula do pecúlio.
4. **Assinatura:** com o seletor em **Signatário 1**, arraste **Assinatura** acima da linha da seção 05 e **Data da assinatura** ao lado.
5. **Retire o destaque amarelo:** selecione tudo → Cor de destaque → Remover cor.
6. Salve e **publique**.

## 2. Modelo de envelope
1. **Iniciar → Modelos de envelopes → Criar um modelo → Fazer upload ▾ → Modelos de documentos** e escolha o modelo acima. O papel "Signatário 1" fica vinculado: não renomeie.
2. Salve. O ID (URL do modelo de envelope) vai em `ADESAO_MODELO_TEMPLATE_ID`, em `src/lib/docusign/adesao.ts`.

## 3. Como o portal usa
- `POST /envelopes` com `compositeTemplates`:
  - `serverTemplates` = modelo de envelope;
  - `inlineTemplates.recipients.signers` traz o titular com `roleName: "Signatário 1"` + canal + `identityVerification`, e o responsável legal (sem papel no modelo) com tabs por âncora `/ass_resp/`;
  - `brandId` vai no envelope.
- `GET/PUT docGenFormFields`, casando pelo `label` → `PUT {status:"sent"}`.
- Validar sem assinar: crie um rascunho, faça o `PUT` dos campos e confira `GET /envelopes/{id}/documents/combined` em cada combinação (PGBL/VGBL × regime × menor × cobertura).
