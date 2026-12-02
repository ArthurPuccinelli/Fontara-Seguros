"""Gera doc-gen/Termo_Adesao_Previdencia_Fontara.docx: base do Modelo de documento da variação
"Modelo DocuSign com cláusulas variáveis" da página /adesao (caso de uso Icatu).

No editor de Modelos de documentos, os {{Campo}} (destacados em amarelo) NÃO viram campos sozinhos:
posicione o cursor sobre cada um, insira o campo de Remetente com o mesmo nome e apague o marcador.
As cláusulas marcadas [REGRA ...] viram blocos condicionais (ver TERMO-ADESAO-SETUP.md).
O bloco do responsável legal traz as âncoras /ass_resp/ e /dt_resp/ em branco: o portal põe ali a
assinatura do responsável (2º signatário), só quando a cláusula de menor entra.
Uso: pip install python-docx && python build_termo_adesao.py
"""
import os

from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'doc-gen', 'Termo_Adesao_Previdencia_Fontara.docx')

NAVY = RGBColor(0x0F, 0x20, 0x44)
MUTED = RGBColor(0x6B, 0x72, 0x80)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RULE = RGBColor(0xB4, 0x53, 0x09)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin, sec.bottom_margin = Cm(1.6), Cm(1.6)

base = doc.styles['Normal']
base.font.name = 'Arial'
base.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
base.font.size = Pt(9.5)
base.font.color.rgb = NAVY
base.paragraph_format.space_after = Pt(0)
base.paragraph_format.line_spacing = 1.2


def run(p, text, bold=False, size=None, color=None, italic=False):
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    if color is not None:
        r.font.color.rgb = color
    return r


def para(text='', bold=False, size=None, color=None, before=0, after=0):
    p = doc.add_paragraph()
    if text:
        run(p, text, bold, size, color)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    return p


def field(p, name, bold=True):
    r = run(p, '{{' + name + '}}', bold=bold)
    r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return r


def rule_line():
    p = para(before=2, after=8)
    pPr = p._p.get_or_add_pPr()
    pb = OxmlElement('w:pBdr')
    bot = OxmlElement('w:bottom')
    bot.set(qn('w:val'), 'single'); bot.set(qn('w:sz'), '6'); bot.set(qn('w:color'), 'D1D5DB')
    pb.append(bot); pPr.append(pb)


def section(num, title):
    p = para(before=10, after=3)
    run(p, f'{num}  ', bold=True, size=9, color=MUTED)
    run(p, title.upper(), bold=True, size=9)


def kv(label, *parts):
    """Linha 'rótulo: valor' onde parts alterna texto fixo e ('campo',)."""
    p = para(after=2)
    run(p, f'{label}: ', color=MUTED)
    for x in parts:
        if isinstance(x, tuple):
            field(p, x[0])
        else:
            run(p, x, bold=True)
    return p


def regra(nome):
    """Etiqueta para o apresentador achar o trecho a selecionar ao criar a regra (apague depois de criar)."""
    p = para(before=6)
    run(p, f'[REGRA {nome}]', bold=True, size=7.5, color=RULE)


def clausula(titulo, texto):
    p = para(before=2, after=1)
    run(p, titulo, bold=True)
    para(texto, after=4)


# ---------- Cabeçalho ----------
p = para(after=0)
run(p, 'FONTARA SEGUROS', bold=True, size=13)
p = para(after=0)
run(p, 'Termo de Adesão · Plano de Previdência Complementar', size=9, color=MUTED)
p = para(before=4)
run(p, 'Protocolo ', size=8.5, color=MUTED); field(p, 'Protocolo')
run(p, '   ·   Emissão ', size=8.5, color=MUTED); field(p, 'Data')
rule_line()

# ---------- 01 Proponente ----------
section('01', 'Proponente')
kv('Nome', ('Nome',))
kv('CPF', ('CPF',))
kv('Menor de idade', ('Menor',))

# ---------- 02 Plano ----------
section('02', 'Plano contratado')
kv('Produto', 'Previdência ', ('Produto',))
kv('Regime tributário', ('Regime',))
kv('Contribuição mensal', 'R$ ', ('Contribuicao',))
kv('Cobertura de risco', ('Cobertura',))

# ---------- 03 Cláusulas variáveis ----------
section('03', 'Condições específicas')

regra('Produto: PGBL | VGBL  (uma regra, duas variantes)')
clausula('Tributação do PGBL',
         'As contribuições podem ser deduzidas da base de cálculo do imposto de renda até o limite de 12% da renda bruta '
         'tributável anual, para quem declara no modelo completo. No resgate ou no recebimento de renda, o imposto incide '
         'sobre o valor total.')
clausula('Tributação do VGBL',
         'As contribuições não são dedutíveis do imposto de renda. No resgate ou no recebimento de renda, o imposto incide '
         'apenas sobre os rendimentos, o que é indicado para quem declara no modelo simplificado ou já atingiu o limite de 12%.')

regra('Regime: Regressivo | Progressivo  (uma regra, duas variantes)')
clausula('Regime regressivo (definitivo)',
         'A alíquota do imposto começa em 35% e cai 5 pontos a cada dois anos de permanência de cada contribuição, até 10% '
         'após dez anos. A opção é irretratável.')
clausula('Regime progressivo (compensável)',
         'O imposto segue a tabela progressiva da pessoa física, com retenção de 15% na fonte no resgate e ajuste na '
         'declaração anual. O participante pode migrar para o regime regressivo até o primeiro resgate.')

regra('Menor = Sim')
clausula('Proponente menor de idade',
         'O plano é contratado em nome de menor, representado por seu responsável legal, identificado abaixo, que assina este '
         'termo e responde pelas obrigações do plano até a maioridade do participante.')
p = para(after=2)
run(p, 'Responsável legal: ', color=MUTED); field(p, 'ResponsavelLegal')
p = para(before=18, after=0)
r = run(p, '/ass_resp/', size=4, color=WHITE)
p = para(after=0)
run(p, '_______________________________________')
p = para(after=4)
run(p, 'Assinatura do responsável legal   ', size=8, color=MUTED)
run(p, '/dt_resp/', size=4, color=WHITE)

regra('Cobertura = Sim')
clausula('Cobertura de risco: pecúlio por morte',
         'Fica contratada, junto ao plano, a cobertura de pecúlio por morte, com capital segurado de R$ 100.000,00 pago aos '
         'beneficiários indicados. Carência de 24 meses para suicídio, nos termos do art. 798 do Código Civil.')

# ---------- 04 Declarações (fixas) ----------
section('04', 'Declarações')
for d in [
    'Declaro que as informações prestadas são verdadeiras e que recebi as condições gerais e o regulamento do plano.',
    'Autorizo o débito das contribuições e o tratamento dos meus dados pessoais conforme a LGPD (Lei 13.709/2018).',
    'Estou ciente de que posso desistir da contratação em até 7 dias, com devolução integral dos valores pagos.',
]:
    para(f'•  {d}', after=3)

# ---------- 05 Assinatura ----------
section('05', 'Assinatura')
para('', before=26)
p = para(after=0)
run(p, '_______________________________________')
p = para(after=0)
field(p, 'Nome')
para('Proponente (assinatura e data inseridas no editor, papel Signatário 1)', size=7.5, color=MUTED)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print('ok', OUT)
