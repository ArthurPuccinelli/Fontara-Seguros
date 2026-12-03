"""Demo D3 (Gestão de Procurações): gera os ativos locais.

Saídas (pasta deste script):
  modelo/Procuracao_Corporativa_Fontara.docx  base do Modelo de documento (marcadores {{Campo}})
  lookup/alcadas_procuracoes.csv              lookup table 1: Empresa x Tipo x Regional x Faixa -> 10 saídas
  lookup/empresas_outorgantes.csv             lookup table 2: Empresa -> razão social, CNPJ, sede...
  amostras/train/*.docx, amostras/test/*.docx procurações preenchidas para treinar/testar as extrações (CLI)
  amostras/gabarito.csv                       valores esperados por documento (ground truth)

Uso:  uv run --with python-docx python build_procuracao.py [modelo|lookup|amostras|tudo]
"""
import csv
import os
import random
import sys
import unicodedata
from datetime import date, timedelta

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dados as D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INK = RGBColor(0x1E, 0x2D, 0x25)
GREEN = RGBColor(0x1F, 0x9D, 0x6A)
MUTED = RGBColor(0x6B, 0x72, 0x6E)
FILL_SOFT = 'EEF8F3'
LINE = 'D5DDD8'

# Rótulos do quadro-resumo: fixos, porque as extrações customizadas os citam.
QUADRO = [
    ('Nº da Procuração', 'NumeroProcuracao'),
    ('Nº do pedido (Agreement Desk)', 'NumeroPedido'),
    ('Empresa outorgante', 'RazaoSocial'),
    ('CNPJ da outorgante', 'CnpjOutorgante'),
    ('Tipo de procuração', 'TipoProcuracao'),
    ('Outorgado', 'OutorgadoNome'),
    ('CPF do outorgado', 'OutorgadoCpf'),
    ('Cargo / qualificação do outorgado', 'OutorgadoCargo'),
    ('Regional', 'Regional'),
    ('Limite de alçada', 'LimiteValor'),
    ('Início da vigência', 'InicioVigencia'),
    ('Término da vigência', 'TerminoVigencia'),
    ('Substabelecimento', 'Substabelecimento'),
    ('Diretores outorgantes', 'DiretoresOutorgantes'),
    ('Base estatutária', 'BaseEstatutaria'),
]


def br(d):
    return d.strftime('%d/%m/%Y')


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)


def borders(table, color=LINE):
    tblPr = table._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{edge}')
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), '4')
        e.set(qn('w:color'), color)
        b.append(e)
    tblPr.append(b)


class Doc:
    """Documento da procuração. `val(campo)` devolve o marcador {{campo}} (modelo) ou o valor (amostra)."""

    def __init__(self, valores=None):
        self.valores = valores  # None = modelo com marcadores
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

    def val(self, campo):
        return f'{{{{{campo}}}}}' if self.valores is None else str(self.valores[campo])

    def p(self, *partes, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=4, size=None, color=None):
        """partes: str (texto) | ('b', str) negrito | ('f', campo) campo, cada campo num run só."""
        par = self.doc.add_paragraph()
        par.alignment = align
        par.paragraph_format.space_before = Pt(before)
        par.paragraph_format.space_after = Pt(after)
        for parte in partes:
            bold = False
            if isinstance(parte, tuple):
                kind, txt = parte
                if kind == 'f':
                    txt, bold = self.val(txt), True
                else:
                    bold = True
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


def montar(valores=None):
    """Monta a procuração. Sem `valores` gera o modelo (todos os blocos condicionais presentes)."""
    d = Doc(valores)
    modelo = valores is None

    d.p(('b', 'INSTRUMENTO PARTICULAR DE PROCURAÇÃO'), align=WD_ALIGN_PARAGRAPH.CENTER, size=15, after=0)
    d.p('Procuração corporativa · ', ('f', 'NumeroProcuracao'), align=WD_ALIGN_PARAGRAPH.CENTER,
        size=9.5, color=MUTED, after=10)

    # Quadro-resumo
    d.titulo('QUADRO-RESUMO', before=2)
    t = d.doc.add_table(rows=len(QUADRO), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(t)
    for i, (rot, campo) in enumerate(QUADRO):
        c0, c1 = t.rows[i].cells
        c0.width, c1.width = Cm(6.2), Cm(10.4)
        shade(c0, FILL_SOFT)
        c0.paragraphs[0].add_run(rot).bold = True
        if campo == 'DiretoresOutorgantes':
            par = c1.paragraphs[0]
            par.add_run(d.val('Outorgante1Nome'))
            par.add_run(' e ')
            par.add_run(d.val('Outorgante2Nome'))
        else:
            c1.paragraphs[0].add_run(d.val(campo))
        for c in (c0, c1):
            for par in c.paragraphs:
                par.paragraph_format.space_after = Pt(1)
                for r in par.runs:
                    r.font.size = Pt(9)

    # Partes
    d.titulo('1. OUTORGANTE')
    d.p(('f', 'RazaoSocial'), ', pessoa jurídica de direito privado, inscrita no CNPJ sob o nº ', ('f', 'CnpjOutorgante'),
        ', com sede em ', ('f', 'SedeOutorgante'), ', neste ato representada, na forma do ', ('f', 'BaseEstatutaria'),
        ', por seus diretores ', ('f', 'Outorgante1Nome'), ' e ', ('f', 'Outorgante2Nome'),
        ' ("Outorgante").')
    d.titulo('2. OUTORGADO')
    d.p(('f', 'OutorgadoNome'), ', inscrito(a) no CPF sob o nº ', ('f', 'OutorgadoCpf'), ', ', ('f', 'OutorgadoCargo'),
        ', lotado(a) na Regional ', ('f', 'Regional'), ' ("Outorgado").')

    # Poderes: um bloco por tipo. No modelo, cada bloco vira uma regra "Se TipoProcuracao = <tipo>".
    d.titulo('3. PODERES')
    d.p('Pelo presente instrumento, a Outorgante nomeia e constitui o Outorgado seu bastante procurador, para a '
        'finalidade de ', ('f', 'Finalidade'), ', conferindo-lhe os poderes especiais a seguir:')
    tipos = D.TIPOS if modelo else [valores['TipoProcuracao']]
    for tipo in tipos:
        d.p(('b', f'Procuração {tipo}. '), D.PODERES[tipo])

    d.titulo('4. LIMITE DE ALÇADA')
    d.p('Os atos praticados com base neste instrumento ficam limitados ao valor de ', ('f', 'LimiteValor'),
        ' por ato ou operação, ou série de atos ou operações vinculadas. Atos acima desse limite dependem de nova '
        'outorga, na forma do Estatuto.')

    d.titulo('5. SUBSTABELECIMENTO')
    opcoes = list(D.SUBSTABELECIMENTO) if modelo else [valores['Substabelecimento']]
    for op in opcoes:
        d.p(D.SUBSTABELECIMENTO[op])

    d.titulo('6. VIGÊNCIA')
    d.p('Este instrumento vigora de ', ('f', 'InicioVigencia'), ' a ', ('f', 'TerminoVigencia'),
        ' (prazo máximo admitido pela matriz de alçadas: ', ('f', 'PrazoMaxMeses'),
        ' meses), extinguindo-se automaticamente na data de término, independentemente de notificação.')

    d.titulo('7. REVOGAÇÃO E DISPOSIÇÕES GERAIS')
    d.p('A presente procuração poderá ser revogada a qualquer tempo pela Outorgante, por notificação escrita ao '
        'Outorgado, e extingue-se também com o desligamento do Outorgado. O Outorgado declara conhecer o Código de '
        'Conduta e a Política de Alçadas da Outorgante. Fica eleito o foro da Comarca de São Paulo/SP.')
    d.p('São Paulo, ', ('f', 'DataEmissao'), '.', align=WD_ALIGN_PARAGRAPH.LEFT, before=8)

    # Assinaturas
    d.titulo('ASSINATURAS', before=14)
    t = d.doc.add_table(rows=3, cols=2)
    for j, campo in enumerate(('Outorgante1Nome', 'Outorgante2Nome')):
        cell_sig, cell_nome, cell_cargo = t.rows[0].cells[j], t.rows[1].cells[j], t.rows[2].cells[j]
        assinatura = '\n\n' if modelo else f'\nAssinado eletronicamente via Docusign em {valores["DataEmissao"]}\n'
        cell_sig.paragraphs[0].add_run(assinatura + '_______________________________').font.size = Pt(9)
        cell_nome.paragraphs[0].add_run(d.val(campo)).bold = True
        cell_cargo.paragraphs[0].add_run(f'Diretor(a) · pela Outorgante').font.size = Pt(8.5)
    d.p('Documento fictício para demonstração · Fontara (grupo fictício)', align=WD_ALIGN_PARAGRAPH.CENTER,
        before=16, size=7.5, color=MUTED)
    return d


# --- Lookup tables -------------------------------------------------------------------------
def gerar_lookup():
    os.makedirs(os.path.join(HERE, 'lookup'), exist_ok=True)
    saidas = list(D.FALLBACK)
    path = os.path.join(HERE, 'lookup', 'alcadas_procuracoes.csv')
    n = 0
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['Empresa', 'TipoProcuracao', 'Regional', 'FaixaAlcada'] + saidas)
        for emp, tipos in D.TIPOS_POR_EMPRESA.items():
            for tipo in tipos:
                for reg in D.REGIONAIS:
                    for faixa in D.FAIXAS:
                        linha = D.linha_alcada(emp, tipo, reg, faixa)
                        w.writerow([D.EMPRESAS[emp]['razao'], tipo, reg, faixa] + [linha[k] for k in saidas])
                        n += 1
    path2 = os.path.join(HERE, 'lookup', 'empresas_outorgantes.csv')
    with open(path2, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['Empresa', 'RazaoSocial', 'CnpjOutorgante', 'SedeOutorgante', 'Regulador', 'DocumentoSocietario'])
        for emp, e in D.EMPRESAS.items():
            w.writerow([e['razao'], e['razao'], e['cnpj'], e['sede'], e['regulador'], e['estatuto']])
    print(f'lookup: {n} linhas em {path}; {len(D.EMPRESAS)} empresas em {path2}')


# --- Amostras de treino/teste --------------------------------------------------------------
OUTORGADOS = [
    ('Beatriz Moraes Antunes', 'Advogada, inscrita na OAB/SP sob o nº 312.448'),
    ('Carlos Eduardo Pacheco', 'Gerente de Tesouraria'),
    ('Daniela Ribeiro Fontes', 'Coordenadora de Sinistros Auto'),
    ('Henrique Tavares Lobo', 'Gerente Regional de Vendas'),
    ('Isabela Cunha Martins', 'Analista Sênior de Compliance Regulatório'),
    ('João Pedro Albuquerque', 'Advogado, inscrito na OAB/PE sob o nº 41.902'),
    ('Kátia Souza Brandão', 'Gerente de Câmbio e Comércio Exterior'),
    ('Luiz Fernando Teles', 'Supervisor de Salvados'),
    ('Mariana Pires Coelho', 'Gerente de Relacionamento com Investidores'),
    ('Nelson Batista Farias', 'Contador, CRC/RS 088.214'),
    ('Olívia Ramos Teixeira', 'Gerente Tributária'),
    ('Pedro Augusto Moreira', 'Gerente de Crédito Corporativo'),
    ('Raquel Dantas Vidal', 'Advogada, inscrita na OAB/GO sob o nº 52.117'),
    ('Thiago Nunes Barreto', 'Gerente de Canais e Corretores'),
    ('Vanessa Lopes Guedes', 'Gestora de Portfólio'),
    ('Wagner Costa Esteves', 'Gerente Administrativo-Financeiro'),
]
FINALIDADES = {
    'Judicial': 'representação em processos judiciais e procedimentos extrajudiciais',
    'Administrativa': 'representação perante órgãos fazendários e previdenciários',
    'Bancária': 'movimentação de contas e aplicações financeiras',
    'Regulatória': 'relacionamento com órgãos reguladores',
    'Sinistros e salvados': 'regulação de sinistros e transferência de salvados',
    'Comercial e corretagem': 'celebração de contratos com corretores e parceiros comerciais',
    'Câmbio e crédito': 'contratação de operações de câmbio, crédito e garantias',
    'Mercado de capitais': 'exercício de voto em assembleias e operações perante a B3',
}
GABARITO_COLS = ['arquivo', 'conjunto'] + [rot for rot, _ in QUADRO]


def gerar_amostras(n_train=10, n_test=6, seed=2026):
    rnd = random.Random(seed)
    hoje = date.today()
    combos = [(e, t) for e, ts in D.TIPOS_POR_EMPRESA.items() for t in ts]
    rnd.shuffle(combos)
    linhas = []
    for i in range(n_train + n_test):
        conjunto = 'train' if i < n_train else 'test'
        emp, tipo = combos[i % len(combos)]
        reg = D.REGIONAIS[i % len(D.REGIONAIS)]
        faixa = D.FAIXAS[rnd.randrange(3)]
        alc = D.linha_alcada(emp, tipo, reg, faixa)
        e = D.EMPRESAS[emp]
        nome, cargo = OUTORGADOS[i % len(OUTORGADOS)]
        meses = min(int(alc['PrazoMaxMeses']), rnd.choice([3, 6, 12, 24]))
        inicio = hoje - timedelta(days=rnd.randrange(10, 300))
        termino = inicio + timedelta(days=30 * meses)
        v = {
            'NumeroProcuracao': f'PRC-{inicio.year}-{100 + i:04d}',
            'NumeroPedido': f'REQ-{200 + i:04d}',
            'RazaoSocial': e['razao'], 'CnpjOutorgante': e['cnpj'], 'SedeOutorgante': e['sede'],
            'TipoProcuracao': tipo,
            'OutorgadoNome': nome, 'OutorgadoCpf': D.cpf_dv(f'{rnd.randrange(10**8, 10**9)}'),
            'OutorgadoCargo': cargo, 'Regional': reg,
            'LimiteValor': alc['LimiteValor'],
            'InicioVigencia': br(inicio), 'TerminoVigencia': br(termino),
            'PrazoMaxMeses': alc['PrazoMaxMeses'],
            'Substabelecimento': alc['PermiteSubstabelecimento'],
            'Outorgante1Nome': alc['Outorgante1Nome'], 'Outorgante2Nome': alc['Outorgante2Nome'],
            'BaseEstatutaria': alc['BaseEstatutaria'],
            'Finalidade': FINALIDADES[tipo], 'DataEmissao': br(inicio),
        }
        v['DiretoresOutorgantes'] = f"{v['Outorgante1Nome']} e {v['Outorgante2Nome']}"
        slug = unicodedata.normalize('NFKD', tipo.split()[0].lower()).encode('ascii', 'ignore').decode()
        arquivo = f"Procuracao_{v['NumeroProcuracao']}_{emp.split()[1]}_{slug}.docx"
        montar(v).save(os.path.join(HERE, 'amostras', conjunto, arquivo))
        linhas.append([arquivo, conjunto] + [v[campo] for _, campo in QUADRO])
    with open(os.path.join(HERE, 'amostras', 'gabarito.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(GABARITO_COLS)
        w.writerows(linhas)
    print(f'amostras: {n_train} treino + {n_test} teste em {os.path.join(HERE, "amostras")}')


def gerar_modelo():
    path = os.path.join(HERE, 'modelo', 'Procuracao_Corporativa_Fontara.docx')
    montar().save(path)
    print(f'modelo: {path}')


if __name__ == '__main__':
    alvo = sys.argv[1] if len(sys.argv) > 1 else 'tudo'
    if alvo in ('modelo', 'tudo'):
        gerar_modelo()
    if alvo in ('lookup', 'tudo'):
        gerar_lookup()
    if alvo in ('amostras', 'tudo'):
        gerar_amostras()
