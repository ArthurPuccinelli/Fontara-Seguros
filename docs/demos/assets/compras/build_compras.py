"""Compras Indiretos (requisição de novo contrato por e-mail): gera os ativos locais.

Saídas (pasta deste script):
  modelo/Contrato_Servicos_Compras_Indiretos.docx  base do Modelo de documento (marcadores {{Campo}})
  knowledge/Politica_Contratacao_Indiretos.docx    knowledge do agente "Fontara Triagem Compras"
  emails/0N_*.txt                                   assunto + corpo dos e-mails de teste
  emails/anexos/*                                   anexos (propostas em PDF, minuta do fornecedor em .docx)
  existente/*.pdf                                   contrato ativo do fornecedor do e-mail 1 (alerta de duplicidade)

Uso:  uv run --with python-docx --with reportlab python build_compras.py
"""
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib import colors

HERE = os.path.dirname(os.path.abspath(__file__))
INK = RGBColor(0x1E, 0x2D, 0x25)
GREEN = RGBColor(0x1F, 0x9D, 0x6A)
FILL_SOFT = 'EEF8F3'
LINE = 'D5DDD8'

FONTARA = {
    'razao': 'Fontara Financial S.A.',
    'cnpj': '12.345.678/0001-90',
    'sede': 'Av. Brigadeiro Faria Lima, 3.500, 12º andar, São Paulo/SP',
}

# Rótulos fixos do quadro-resumo (o Agreement Manager e o agente os citam).
# Agent Studio: no máximo 5 saídas por agente. O agente "Fontara Triagem Compras" dá RepFornecedorNome;
# o "Fontara Dados Contrato" dá Contratada, Objeto, ValorTotal, CondicoesComerciais e Vigencia;
# NumeroPedido vem do Request ID do Agreement Desk.
QUADRO = [
    ('Nº do pedido (Agreement Desk)', 'NumeroPedido'),
    ('Contratada (razão social e CNPJ)', 'Contratada'),
    ('Representante da contratada', 'RepFornecedorNome'),
    ('Objeto, categoria, unidade e Bid', 'Objeto'),
    ('Valor total do contrato', 'ValorTotal'),
    ('Pagamento e reajuste', 'CondicoesComerciais'),
    ('Vigência', 'Vigencia'),
]


# ---------------------------------------------------------------- docx helpers
def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)


def borders(table, color=LINE):
    b = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{edge}')
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), '4')
        e.set(qn('w:color'), color)
        b.append(e)
    table._tbl.tblPr.append(b)


class Doc:
    def __init__(self):
        self.doc = Document()
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.left_margin = sec.right_margin = Cm(2.2)
        sec.top_margin, sec.bottom_margin = Cm(1.6), Cm(1.6)
        st = self.doc.styles['Normal']
        st.font.name = 'Arial'
        st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
        st.font.size = Pt(10)
        st.font.color.rgb = INK
        st.paragraph_format.space_after = Pt(4)
        st.paragraph_format.line_spacing = 1.2

    def p(self, *partes, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=4, size=None, color=None):
        """partes: str | ('b', str) negrito | ('f', campo) marcador {{campo}} num run só."""
        par = self.doc.add_paragraph()
        par.alignment = align
        par.paragraph_format.space_before = Pt(before)
        par.paragraph_format.space_after = Pt(after)
        for parte in partes:
            bold = False
            if isinstance(parte, tuple):
                kind, txt = parte
                bold = True
                if kind == 'f':
                    txt = '{{' + txt + '}}'
            else:
                txt = parte
            r = par.add_run(txt)
            r.bold = bold
            if size:
                r.font.size = Pt(size)
            if color is not None:
                r.font.color.rgb = color
        return par

    def titulo(self, txt, size=11, before=8):
        return self.p(('b', txt), align=WD_ALIGN_PARAGRAPH.LEFT, before=before, after=3, size=size, color=GREEN)

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.doc.save(path)
        print('ok', os.path.relpath(path, HERE))


# ---------------------------------------------------------------- modelo
def modelo():
    d = Doc()
    d.p(('b', 'CONTRATO DE PRESTAÇÃO DE SERVIÇOS'), align=WD_ALIGN_PARAGRAPH.CENTER, size=15, after=0)
    d.p('Compras Indiretos · Minuta padrão Fontara · Pedido ', ('f', 'NumeroPedido'),
        align=WD_ALIGN_PARAGRAPH.CENTER, size=9, after=10)

    d.titulo('QUADRO-RESUMO', before=4)
    t = d.doc.add_table(rows=0, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(t)
    for rotulo, campo in QUADRO:
        row = t.add_row().cells
        row[0].width, row[1].width = Cm(6), Cm(10.6)
        shade(row[0], FILL_SOFT)
        row[0].paragraphs[0].add_run(rotulo).bold = True
        r = row[1].paragraphs[0].add_run('{{' + campo + '}}')
        r.bold = True

    d.titulo('PARTES')
    d.p(('b', 'CONTRATANTE: '), f"{FONTARA['razao']}, inscrita no CNPJ sob o nº {FONTARA['cnpj']}, com sede na "
        f"{FONTARA['sede']}, neste ato representada por seu Diretor de Compras Indiretos.")
    d.p(('b', 'CONTRATADA: '), ('f', 'Contratada'), ', neste ato representada por ', ('f', 'RepFornecedorNome'), '.')
    d.p('As partes acima qualificadas celebram o presente Contrato, resultado do processo de concorrência '
        'conduzido pela área de Compras Indiretos, que se regerá pelas cláusulas a seguir.')

    clausulas = [
        ('CLÁUSULA 1ª – DO OBJETO',
         ['A CONTRATADA prestará à CONTRATANTE os serviços de ', ('f', 'Objeto'), ', conforme a proposta vencedora '
          'do processo de concorrência, que integra este Contrato como Anexo I.']),
        ('CLÁUSULA 2ª – DA VIGÊNCIA',
         ['Este Contrato vigora de ', ('f', 'Vigencia'), ', podendo ser prorrogado por termo aditivo assinado pelas partes com antecedência mínima de 30 (trinta) '
          'dias do seu término. Não há renovação automática.']),
        ('CLÁUSULA 3ª – DO PREÇO E DO REAJUSTE',
         ['Pelos serviços, a CONTRATANTE pagará o valor total de ', ('f', 'ValorTotal'),
          ', já incluídos todos os tributos, encargos e despesas. Na falta de índice definido, aplica-se a variação do IPCA/IBGE a cada 12 meses.']),
        ('CLÁUSULA 4ª – DO PAGAMENTO',
         ['Pagamento e reajuste: ', ('f', 'CondicoesComerciais'), '. O pagamento depende de nota fiscal aceita pela '
          'área requisitante. Pagamentos somente por boleto ou crédito em conta de titularidade da CONTRATADA.']),
        ('CLÁUSULA 5ª – DOS NÍVEIS DE SERVIÇO',
         ['A CONTRATADA cumprirá os níveis de serviço (SLA) da proposta. Descumprimento por dois meses '
          'consecutivos autoriza glosa de até 5% (cinco por cento) da fatura do mês, limitada a 10% (dez por '
          'cento) do valor anual do Contrato.']),
        ('CLÁUSULA 6ª – DA RESPONSABILIDADE',
         ['Cada parte responde pelos danos diretos que causar à outra. A responsabilidade total de cada parte fica '
          'limitada ao valor total do Contrato, exceto em casos de dolo, culpa grave, violação de '
          'confidencialidade ou da legislação de proteção de dados.']),
        ('CLÁUSULA 7ª – DA PROTEÇÃO DE DADOS (LGPD)',
         ['A CONTRATADA tratará dados pessoais apenas para executar este Contrato, como operadora, seguindo as '
          'instruções da CONTRATANTE e a Lei nº 13.709/2018, e comunicará qualquer incidente em até 48 '
          '(quarenta e oito) horas.']),
        ('CLÁUSULA 8ª – ANTICORRUPÇÃO E CÓDIGO DE CONDUTA',
         ['A CONTRATADA declara conhecer e cumprir a Lei nº 12.846/2013 e o Código de Conduta de Fornecedores '
          'da CONTRATANTE.']),
        ('CLÁUSULA 9ª – DA RESCISÃO',
         ['Qualquer parte pode rescindir este Contrato sem ônus mediante aviso prévio de 30 (trinta) dias, ou '
          'de imediato em caso de descumprimento não sanado em 10 (dez) dias após notificação.']),
        ('CLÁUSULA 10ª – DO FORO',
         ['Fica eleito o foro da Comarca de São Paulo/SP. As partes concordam com a assinatura eletrônica deste '
          'Contrato, nos termos da MP nº 2.200-2/2001 e da Lei nº 14.063/2020.']),
    ]
    for titulo, partes in clausulas:
        d.titulo(titulo)
        d.p(*partes)

    d.p('São Paulo, na data da última assinatura eletrônica.', before=10, after=16)
    t = d.doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell, (quem, papel) in zip(t.rows[0].cells, [
        (('b', 'CONTRATADA'), ('f', 'RepFornecedorNome')),
        (('b', FONTARA['razao']), ('b', 'Diretor de Compras Indiretos')),
    ]):
        par = cell.paragraphs[0]
        par.add_run('\n\n\n______________________________\n')
        r = par.add_run('{{' + quem[1] + '}}' if quem[0] == 'f' else quem[1])
        r.bold = True
        par.add_run('\n')
        par.add_run('{{' + papel[1] + '}}' if papel[0] == 'f' else papel[1])
    d.save(os.path.join(HERE, 'modelo', 'Contrato_Servicos_Compras_Indiretos.docx'))


# ---------------------------------------------------------------- política
def politica():
    d = Doc()
    d.p(('b', 'Fontara Financial · Política de Contratação de Compras Indiretos'), size=14,
        align=WD_ALIGN_PARAGRAPH.LEFT, after=8)
    secoes = [
        ('1. Escopo', [
            'Vale para contratos novos de bens e serviços indiretos (facilities, limpeza, segurança, manutenção, '
            'TI de apoio, marketing, viagens, consultorias) fechados pelo time de Compras após concorrência (Bid).',
            'Renovações, aditivos, contratos de seguros/resseguros e contratos com clientes não estão no escopo.']),
        ('2. Abertura do pedido', [
            'O comprador abre o pedido enviando um e-mail ao Agreement Desk com: fornecedor vencedor e CNPJ, '
            'representante (nome e e-mail), número do Bid, objeto, unidade/local, valor total, condição de '
            'pagamento, reajuste e vigência. A proposta vencedora vai anexa.']),
        ('3. Qual modelo de contrato usar', [
            'Regra geral: MINUTA PADRÃO FONTARA ("Modelo Fontara"). É o caso quando o e-mail não traz minuta do '
            'fornecedor, ou traz só a proposta comercial, ou pede expressamente o "nosso modelo".',
            'MODELO DO FORNECEDOR: só quando o e-mail diz que o fornecedor exige assinar a minuta dele e essa '
            'minuta vem anexa (normalmente .docx com cláusulas do fornecedor). Esses pedidos vão para o Jurídico, '
            'que revisa a minuta com o playbook de Compras Indiretos antes de qualquer assinatura.',
            'Se o pedido não for de contrato novo de indiretos, classifique como "Outro". Dados faltando NÃO tornam o '
            'pedido "Outro": um pedido de contrato novo incompleto segue no Modelo Fontara com os dados disponíveis.']),
        ('3.1 Dados incompletos', [
            'Os dados podem vir só no corpo do e-mail; o anexo é opcional. Informação faltante não bloqueia o fluxo: '
            'a minuta é gerada com o que existir ("A definir" no que faltar) e o comprador é avisado do que completar.',
            'Sem e-mail válido do representante do fornecedor, a minuta não é enviada para assinatura até o comprador '
            'informar o dado.']),
        ('4. Alçadas de aprovação (valor total do contrato)', [
            'Até R$ 1.000.000,00: aprovação do Gestor de Compras.',
            'Acima de R$ 1.000.000,00: Gestor de Compras e Diretor de Compras Indiretos.',
            'Faixas para o campo FaixaValor: "Ate R$ 1 mi" ou "Acima de R$ 1 mi".',
            'Valor total não informado: aplicar a alçada mais rigorosa ("Acima de R$ 1 mi").']),
        ('5. Quem assina', [
            'Pela Fontara: o Diretor de Compras Indiretos. Pelo fornecedor: o representante indicado no e-mail.']),
        ('6. Cláusulas inegociáveis da minuta padrão', [
            'Foro de São Paulo/SP; LGPD com aviso de incidente em 48 h; anticorrupção; responsabilidade limitada '
            'ao valor do contrato (exceto dolo, culpa grave, confidencialidade e dados); sem renovação automática; '
            'rescisão sem ônus com 30 dias de aviso. Pedido de mudança nesses pontos = modelo do fornecedor / Jurídico.']),
        ('7. Duplicidade', [
            'Antes de contratar, verifique no Agreement Manager se já existe contrato ativo com o mesmo fornecedor '
            'e objeto. Se existir, registre em Alertas (número, vigência e valor) para o comprador avaliar aditivo.']),
    ]
    for titulo, pars in secoes:
        d.titulo(titulo)
        for t in pars:
            d.p(t)
    d.save(os.path.join(HERE, 'knowledge', 'Politica_Contratacao_Indiretos.docx'))


# ---------------------------------------------------------------- pdf helpers
def pdf(path, titulo, blocos, tabela=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ss = getSampleStyleSheet()
    body = ParagraphStyle('b', parent=ss['BodyText'], fontName='Helvetica', fontSize=10, leading=14)
    h = ParagraphStyle('h', parent=ss['Heading2'], fontName='Helvetica-Bold', fontSize=14,
                       textColor=colors.HexColor('#1F2D4D'))
    story = [Paragraph(titulo, h), Spacer(1, 0.3 * cm)]
    if tabela:
        t = Table([[Paragraph(f'<b>{a}</b>', body), Paragraph(b, body)] for a, b in tabela],
                  colWidths=[5.5 * cm, 11 * cm])
        t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#C8CFD8')),
                               ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#EEF2F8')),
                               ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
        story += [t, Spacer(1, 0.4 * cm)]
    for b in blocos:
        story += [Paragraph(b, body), Spacer(1, 0.2 * cm)]
    SimpleDocTemplate(path, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                      topMargin=2 * cm, bottomMargin=2 * cm).build(story)
    print('ok', os.path.relpath(path, HERE))


# ---------------------------------------------------------------- casos
CASOS = [
    {
        'arq': '01_facilities_limpeza_modelo_fontara',
        'assunto': 'Novo contrato - Limpeza e conservação CD Cajamar - BID-2026-118',
        'corpo': """Olá, time do Jurídico,

Concluímos o BID-2026-118 (limpeza e conservação do CD Cajamar) e precisamos do contrato com o fornecedor vencedor, no nosso modelo padrão.

- Fornecedor: Limpa Bem Serviços de Facilities Ltda.
- CNPJ: 23.456.789/0001-12
- Representante: Carla Mendes (carla.mendes@limpabem.example)
- Categoria: Facilities
- Objeto: limpeza, conservação e jardinagem, com 6 postos de segunda a sábado
- Unidade: Centro de Distribuição Cajamar/SP
- Valor total: R$ 280.800,00 (12 meses)
- Pagamento: mensal, 30 dias após o aceite da nota fiscal
- Reajuste: IPCA anual
- Vigência: 01/01/2027 a 31/12/2027

A proposta vencedora segue anexa. Se puderem, preciso assinado até o dia 20.

Obrigado,
Renata Alves
Compras Indiretos - Fontara""",
        'anexo': ('Proposta_LimpaBem_BID-2026-118.pdf', 'Limpa Bem Serviços de Facilities Ltda.', [
            ('Cliente', 'Fontara Financial S.A.'), ('Processo', 'BID-2026-118'),
            ('Escopo', 'Limpeza, conservação e jardinagem · 6 postos · seg. a sáb.'),
            ('Local', 'Centro de Distribuição Cajamar/SP'), ('Valor mensal', 'R$ 23.400,00'),
            ('Valor total (12 meses)', 'R$ 280.800,00'), ('Pagamento', '30 dias após aceite da NF'),
            ('Reajuste', 'IPCA anual'), ('Validade da proposta', '60 dias')]),
    },
    {
        'arq': '02_seguranca_acima_alcada',
        'assunto': 'Contrato novo - Segurança patrimonial Regional Sul - BID-2026-131',
        'corpo': """Pessoal,

Fechamos a negociação da segurança patrimonial das agências da Regional Sul (BID-2026-131). Pode seguir na minuta padrão da Fontara.

Fornecedor vencedor: Vigilância Atlas Segurança Patrimonial S.A., CNPJ 34.567.890/0001-23
Assina pelo fornecedor: Marcos Teixeira, diretor comercial (marcos.teixeira@atlasseg.example)
Categoria: Segurança
Objeto: vigilância armada e desarmada 24x7, 14 postos, com monitoramento eletrônico
Unidade: Agências Regional Sul (Curitiba, Porto Alegre e Florianópolis)
Valor total: R$ 1.428.000,00 para 24 meses
Pagamento: mensal, 45 dias da NF
Reajuste: anual pela convenção coletiva dos vigilantes, limitado ao IPCA + 2%
Vigência: 01/02/2027 a 31/01/2029

Proposta final anexa.

Abs,
Felipe Duarte
Compras Indiretos""",
        'anexo': ('Proposta_Atlas_BID-2026-131.pdf', 'Vigilância Atlas Segurança Patrimonial S.A.', [
            ('Cliente', 'Fontara Financial S.A.'), ('Processo', 'BID-2026-131'),
            ('Escopo', 'Vigilância armada e desarmada 24x7 · 14 postos · monitoramento eletrônico'),
            ('Local', 'Agências Regional Sul (Curitiba, Porto Alegre, Florianópolis)'),
            ('Valor mensal', 'R$ 59.500,00'), ('Valor total (24 meses)', 'R$ 1.428.000,00'),
            ('Pagamento', '45 dias da NF'), ('Reajuste', 'Convenção coletiva, limitado a IPCA + 2%')]),
    },
    {
        'arq': '03_manutencao_modelo_fornecedor',
        'assunto': 'Contrato manutenção predial Sede - BID-2026-140 (minuta do fornecedor)',
        'corpo': """Oi, Jurídico,

O BID-2026-140 (manutenção predial preventiva e corretiva da Sede) foi fechado com a Predial Prime Engenharia Ltda., CNPJ 45.678.901/0001-34.
Representante: Eduardo Lima (eduardo.lima@predialprime.example).

O fornecedor exige assinar a minuta dele (segue anexa), não aceitou o nosso modelo. Valor total de R$ 612.000,00 por 24 meses, pagamento mensal em 30 dias, reajuste IGP-M, vigência de 01/03/2027 a 28/02/2029, unidade Sede Faria Lima.

Consegue revisar?

Obrigada,
Juliana Rocha
Compras Indiretos""",
    },
]


CASOS.append({
    'arq': '04_incompleto_so_corpo',
    'assunto': 'Contrato novo - Coffee break e copa Sede',
    'corpo': """Oi, time,

Fechamos com a Sabor & Cia Alimentação Corporativa Ltda. o serviço de coffee break e copa da Sede Faria Lima (BID-2026-152), no nosso modelo de contrato.
Pagamento mensal, 30 dias da NF, reajuste IPCA. Vigência de 12 meses a partir de 01/02/2027.
Ainda não tenho o contato de quem assina pelo fornecedor nem o valor fechado consolidado.

Obrigado,
Paulo Nogueira
Compras Indiretos""",
})


def minuta_fornecedor():
    d = Doc()
    d.p(('b', 'PREDIAL PRIME ENGENHARIA LTDA.'), align=WD_ALIGN_PARAGRAPH.CENTER, size=13, after=0)
    d.p(('b', 'CONTRATO DE MANUTENÇÃO PREDIAL Nº PP-2027-014'), align=WD_ALIGN_PARAGRAPH.CENTER, after=10)
    d.p('CONTRATADA: Predial Prime Engenharia Ltda., CNPJ 45.678.901/0001-34. CONTRATANTE: Fontara Financial S.A., '
        'CNPJ 12.345.678/0001-90.')
    for t, txt in [
        ('1. Objeto', 'Manutenção predial preventiva e corretiva (elétrica, hidráulica, civil e ar-condicionado) na '
                      'Sede Faria Lima, conforme proposta do BID-2026-140.'),
        ('2. Prazo', 'De 01/03/2027 a 28/02/2029, renovando-se automaticamente por iguais períodos se nenhuma parte '
                     'se manifestar com 120 dias de antecedência.'),
        ('3. Preço', 'R$ 25.500,00 mensais (R$ 612.000,00 no período), reajustados anualmente pelo IGP-M/FGV.'),
        ('4. Multa rescisória', 'A rescisão antecipada pela CONTRATANTE, por qualquer motivo, obriga ao pagamento de '
                                'multa de 50% das parcelas vincendas.'),
        ('5. Responsabilidade', 'A responsabilidade da CONTRATADA limita-se ao valor de uma mensalidade, inclusive '
                                'por danos a terceiros e por tratamento de dados pessoais.'),
        ('6. Dados pessoais', 'A CONTRATADA comunicará incidentes de segurança em prazo razoável.'),
        ('7. Foro', 'Fica eleito o foro da Comarca de Campinas/SP.'),
    ]:
        d.titulo(t)
        d.p(txt)
    d.p('Campinas, ____ de __________ de 2027.', before=12)
    d.save(os.path.join(HERE, 'emails', 'anexos', 'Minuta_PredialPrime_PP-2027-014.docx'))


def contrato_existente():
    pdf(os.path.join(HERE, 'existente', 'Contrato_LimpaBem_Sede_2025.pdf'),
        'Contrato de Prestação de Serviços · Limpeza e Conservação · Sede', [
            'CONTRATANTE: Fontara Financial S.A., CNPJ 12.345.678/0001-90. CONTRATADA: Limpa Bem Serviços de '
            'Facilities Ltda., CNPJ 23.456.789/0001-12, representada por Carla Mendes.',
            '<b>Cláusula 1ª – Objeto.</b> Limpeza e conservação da Sede Faria Lima, 8 postos.',
            '<b>Cláusula 2ª – Vigência.</b> De 01/04/2025 a 31/03/2027, sem renovação automática.',
            '<b>Cláusula 3ª – Preço.</b> Valor total de R$ 412.800,00 (24 meses), pagamento mensal em 30 dias, '
            'reajuste anual pelo IPCA.',
            '<b>Cláusula 4ª – Foro.</b> Comarca de São Paulo/SP.',
            'São Paulo, 20 de março de 2025. Assinado eletronicamente por Fontara Financial S.A. e Limpa Bem '
            'Serviços de Facilities Ltda.'],
        tabela=[('Contrato', 'CT-IND-2025-042'), ('Fornecedor', 'Limpa Bem Serviços de Facilities Ltda.'),
                ('Vigência', '01/04/2025 a 31/03/2027'), ('Valor total', 'R$ 412.800,00')])


def emails():
    for c in CASOS:
        path = os.path.join(HERE, 'emails', c['arq'] + '.txt')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(f"Para: fontara-financial@mail31.demo.docusign.net\nAssunto: {c['assunto']}\n\n{c['corpo']}\n")
        print('ok', os.path.relpath(path, HERE))
        if 'anexo' in c:
            nome, forn, tab = c['anexo']
            pdf(os.path.join(HERE, 'emails', 'anexos', nome), f'Proposta comercial · {forn}',
                ['Proposta vencedora do processo de concorrência, válida nos termos acima. '
                 'Preços com todos os tributos inclusos.'], tabela=tab)
    minuta_fornecedor()


if __name__ == '__main__':
    modelo()
    politica()
    emails()
    contrato_existente()
