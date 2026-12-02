"""Gera o Termo de Adesão "do sistema da seguradora" (variação por âncora da página /adesao).

Saídas:
  - doc-gen/Termo_Adesao_Sistema.docx            (modelo com {{placeholders}}, editável no Word/Google Docs)
  - src/lib/adesao/termoSistemaDocx.ts            (o mesmo .docx em base64, preenchido em tempo de execução)

Regras do template (o portal depende delas):
  - cada {{Campo}} fica num único run do Word (o preenchimento troca o texto dentro do XML);
  - o bloco do responsável legal fica entre os parágrafos-marcador [[RESP_INICIO]] e [[RESP_FIM]];
    o portal remove o bloco inteiro quando não há menor, ou só os marcadores quando há;
  - as âncoras DocuSign ficam VISÍVEIS em cinza claro: /ass_titular/, /dt_titular/, /rub_titular/ (rodapé),
    /ass_resp/, /dt_resp/.
Uso: uv run --with python-docx python build_termo_sistema.py
"""
import base64
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(HERE, 'doc-gen', 'Termo_Adesao_Sistema.docx')
OUT_TS = os.path.join(ROOT, 'src', 'lib', 'adesao', 'termoSistemaDocx.ts')

INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x6B, 0x72, 0x80)
ANCHOR = RGBColor(0xBF, 0xBF, 0xBF)  # cinza claro: âncora visível, discreta
LINE = 'D1D5DB'
FILL = 'F3F4F6'

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2)
sec.top_margin, sec.bottom_margin = Cm(1.5), Cm(1.8)
sec.footer_distance = Cm(0.8)

base = doc.styles['Normal']
base.font.name = 'Arial'
base.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
base.font.size = Pt(9)
base.font.color.rgb = INK
base.paragraph_format.space_after = Pt(0)
base.paragraph_format.line_spacing = 1.15


def run(p, text, bold=False, size=None, color=None, italic=False):
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    if color is not None:
        r.font.color.rgb = color
    return r


def para(text='', bold=False, size=None, color=None, before=0, after=0, align=None):
    p = doc.add_paragraph()
    if text:
        run(p, text, bold, size, color)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    if align is not None:
        p.alignment = align
    return p


def anchor(p, text):
    return run(p, text, size=7, color=ANCHOR)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), fill)
    tcPr.append(sh)


def borders(table):
    tblPr = table._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for edge in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), '4'); el.set(qn('w:color'), LINE)
        b.append(el)
    tblPr.append(b)


def widths(table, cms):
    table.autofit = False
    for row in table.rows:
        for i, w in enumerate(cms):
            row.cells[i].width = Cm(w)


def section(title):
    t = doc.add_table(rows=1, cols=1)
    borders(t)
    c = t.rows[0].cells[0]
    shade(c, FILL)
    run(c.paragraphs[0], title.upper(), bold=True, size=8.5)
    widths(t, [17])
    para(after=2)


def grid(rows, cols=4):
    """rows: lista de linhas; cada linha é lista de (rótulo, valor) que ocupam 1 célula cada."""
    t = doc.add_table(rows=len(rows), cols=cols)
    borders(t)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, line in enumerate(rows):
        for j, (k, v) in enumerate(line):
            if not k:
                continue
            c = t.rows[i].cells[j]
            run(c.paragraphs[0], k, size=7, color=MUTED)
            p2 = c.add_paragraph()
            run(p2, v, bold=True, size=8.5)
    widths(t, [17 / cols] * cols)
    for i, line in enumerate(rows):  # rótulo vazio = célula estende a anterior
        for j in range(len(line) - 1, 0, -1):
            if not line[j][0]:
                merged = t.rows[i].cells[j - 1].merge(t.rows[i].cells[j])
                for extra in merged.paragraphs[2:]:
                    extra._p.getparent().remove(extra._p)
    para(after=4)
    return t


def marker(text):
    p = para(after=0)
    run(p, text, size=6, color=ANCHOR)


# ---------------- Cabeçalho ----------------
t = doc.add_table(rows=1, cols=2)
widths(t, [10.5, 6.5])
c1, c2 = t.rows[0].cells
run(c1.paragraphs[0], '{{Marca}}', bold=True, size=15)
p = c1.add_paragraph(); run(p, 'Vida e Previdência S.A. · CNPJ 00.000.000/0001-00 · Processo SUSEP 15414.900000/2026-00', size=7, color=MUTED)
p = c2.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run(p, 'Proposta nº ', size=8, color=MUTED); run(p, '{{Proposta}}', bold=True, size=9)
p = c2.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run(p, 'Emitida em ', size=8, color=MUTED); run(p, '{{Data}}', size=8)
p = c2.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run(p, 'Canal: parceiro · Sistema de Emissão', size=7, color=MUTED)

para('TERMO DE ADESÃO E PROPOSTA DE INSCRIÇÃO', bold=True, size=12, before=12, after=1, align=WD_ALIGN_PARAGRAPH.CENTER)
para('Plano de Previdência Complementar Aberta — modalidade Contribuição Variável', size=8.5, color=MUTED, after=10, align=WD_ALIGN_PARAGRAPH.CENTER)

# ---------------- 1. Proponente ----------------
section('1. Dados do proponente (participante)')
grid([
    [('Nome completo', '{{Nome}}'), ('', ''), ('CPF', '{{CPF}}'), ('Data de nascimento', '{{Nascimento}}')],
    [('Documento de identidade', 'RG 12.345.678-9 SSP/SP'), ('Estado civil', 'Casado(a)'), ('Profissão', 'Analista administrativo'), ('Renda mensal', 'R$ 8.500,00')],
    [('Endereço residencial', 'Av. Paulista, 1000 — ap. 52'), ('Bairro / Cidade', 'Bela Vista · São Paulo/SP'), ('CEP', '01310-100'), ('Nacionalidade', 'Brasileira')],
    [('E-mail', '{{Email}}'), ('', ''), ('Celular', '{{Celular}}'), ('Proponente menor de idade', '{{Menor}}')],
])

# ---------------- 2. Responsável legal (opcional) ----------------
marker('[[RESP_INICIO]]')
section('2. Responsável legal (proponente menor de idade)')
grid([
    [('Nome completo', '{{RespNome}}'), ('', ''), ('CPF', '{{RespCPF}}'), ('Grau de parentesco', 'Pai / Mãe / Tutor(a)')],
    [('E-mail', '{{RespEmail}}'), ('', ''), ('Celular', '{{RespCelular}}'), ('Documento', 'RG apresentado')],
])
marker('[[RESP_FIM]]')

# ---------------- 3. Plano ----------------
section('3. Plano contratado')
grid([
    [('Produto', 'Previdência {{Produto}}'), ('Regime de tributação', '{{Regime}}'), ('Tábua biométrica', 'BR-EMSsb-v.2021'), ('Taxa de juros', '0% a.a.')],
    [('Contribuição mensal', 'R$ {{Contribuicao}}'), ('Dia do débito', '10'), ('Forma de pagamento', 'Débito em conta'), ('Carregamento', '0% (postecipado)')],
    [('Aporte inicial', 'R$ 0,00'), ('Fundo (FIE)', 'Renda Fixa Moderado FIC FIM'), ('Taxa de administração', '1,00% a.a.'), ('Idade de saída', '65 anos')],
])

# ---------------- 4. Cobertura de risco ----------------
section('4. Cobertura de risco adicional')
grid([
    [('Pecúlio por morte', '{{Cobertura}}'), ('Capital segurado', '{{Capital}}'), ('Contribuição do risco', '{{PremioRisco}}'), ('Carência', '24 meses (suicídio)')],
])

# ---------------- 5. Beneficiários ----------------
section('5. Beneficiários (em caso de morte do participante)')
t = doc.add_table(rows=3, cols=4)
borders(t)
for j, h in enumerate(['Nome', 'Parentesco', 'CPF', '%']):
    run(t.rows[0].cells[j].paragraphs[0], h, bold=True, size=7.5, color=MUTED)
    shade(t.rows[0].cells[j], FILL)
for j, v in enumerate(['Maria Silva', 'Cônjuge', '529.982.240-59', '50']):
    run(t.rows[1].cells[j].paragraphs[0], v, size=8.5)
for j, v in enumerate(['Lucas Silva', 'Filho(a)', '111.444.777-35', '50']):
    run(t.rows[2].cells[j].paragraphs[0], v, size=8.5)
widths(t, [7, 3.5, 4, 2.5])
para('Na falta de indicação, o saldo é pago aos herdeiros legais, na forma do art. 792 do Código Civil.', size=7.5, color=MUTED, before=2, after=6)

# ---------------- 6. Declarações ----------------
doc.add_page_break()  # página 2 = declarações + assinaturas (paginação previsível na conversão da DocuSign)
section('6. Declarações do proponente')
declaracoes = [
    'Declaro que as informações prestadas nesta proposta são verdadeiras e completas, e que estou ciente de que omissões ou inexatidões podem acarretar a perda de direitos, nos termos do art. 766 do Código Civil.',
    'Declaro ter recebido, lido e concordado com o Regulamento do Plano, as Condições Gerais, o Extrato de Informações e a lâmina do fundo, disponíveis também no site da seguradora.',
    'Declaro estar ciente de que a opção pelo regime regressivo de tributação é irretratável, e que a opção pelo regime progressivo pode ser alterada para o regressivo até o primeiro resgate ou recebimento de renda.',
    'Declaro NÃO ser Pessoa Exposta Politicamente (PEP), nos termos da Circular SUSEP 612/2020, e não ser contribuinte fiscal nos Estados Unidos (FATCA).',
    'Autorizo o débito das contribuições na conta indicada e o tratamento dos meus dados pessoais para as finalidades deste contrato, nos termos da Lei 13.709/2018 (LGPD).',
    'Estou ciente de que posso desistir desta contratação em até 7 (sete) dias corridos a contar da assinatura, com devolução integral dos valores pagos, atualizados.',
    'Estou ciente de que a aceitação da proposta está sujeita à análise da seguradora, que se manifestará em até 15 dias; o silêncio após esse prazo implica aceitação.',
]
for i, d in enumerate(declaracoes, 1):
    p = para(after=3)
    run(p, f'6.{i}  ', bold=True, size=8)
    run(p, d, size=8)

para('Foro: fica eleito o foro do domicílio do participante para dirimir questões oriundas deste termo.', size=8, before=4, after=10)

# ---------------- 7. Assinaturas ----------------
section('7. Assinaturas')
para('Local e data: São Paulo, {{Data}}', size=8.5, before=2, after=14)


def no_split(table):
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        el = OxmlElement('w:cantSplit'); el.set(qn('w:val'), 'true'); trPr.append(el)


def assinatura(anc_ass, anc_dt, nome, papel):
    t = doc.add_table(rows=1, cols=2)
    widths(t, [10, 7])
    no_split(t)
    a, b = t.rows[0].cells
    p = a.paragraphs[0]
    anchor(p, anc_ass)
    p = a.add_paragraph(); p.paragraph_format.space_before = Pt(18)
    run(p, '________________________________________', color=MUTED)
    p = a.add_paragraph(); run(p, nome, bold=True, size=8.5)
    p = a.add_paragraph(); run(p, papel, size=7.5, color=MUTED)
    p = b.paragraphs[0]
    run(p, 'Data da assinatura', size=7.5, color=MUTED)
    p = b.add_paragraph(); p.paragraph_format.space_before = Pt(4)
    anchor(p, anc_dt)
    para(after=10)


assinatura('/ass_titular/', '/dt_titular/', '{{Nome}}', 'Proponente / participante · CPF {{CPF}}')
marker('[[RESP_INICIO]]')
assinatura('/ass_resp/', '/dt_resp/', '{{RespNome}}', 'Responsável legal · CPF {{RespCPF}}')
marker('[[RESP_FIM]]')

para('Assinatura eletrônica com validade jurídica nos termos da MP 2.200-2/2001 e da Lei 14.063/2020. '
     'O certificado de conclusão com a trilha de auditoria integra este documento.', size=7, color=MUTED, before=4)

# ---------------- Rodapé com rubrica ----------------
fp = sec.footer.paragraphs[0]
run(fp, 'Proposta {{Proposta}} · documento gerado pelo Sistema de Emissão · uso exclusivo da seguradora e do participante', size=6.5, color=MUTED)
fp2 = sec.footer.add_paragraph(); fp2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run(fp2, 'Rubrica do participante: ', size=7, color=MUTED)
anchor(fp2, '/rub_titular/')

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
with open(OUT, 'rb') as f:
    b64 = base64.b64encode(f.read()).decode()
with open(OUT_TS, 'w') as f:
    f.write('// GERADO por docs/demos/assets/build_termo_sistema.py — não edite à mão.\n')
    f.write('// Termo de Adesão "do sistema" (.docx) com {{placeholders}}, marcadores [[RESP_INICIO]]/[[RESP_FIM]] e âncoras visíveis.\n')
    f.write(f'export const TERMO_SISTEMA_DOCX_BASE64 =\n  {b64!r}\n'.replace("'", "'"))
print('ok', OUT, OUT_TS, len(b64) // 1024, 'KB b64')
