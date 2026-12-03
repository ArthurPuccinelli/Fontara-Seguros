"""Ativos da demo D4 "Verificação de Poderes" (Agreement Desk + agente próprio).

Gera, a partir dos dados fictícios da D3 (../procuracoes/dados.py e o gabarito das procurações):
  documentos/  5 documentos de terceiros para anexar no pedido "Assinatura com poderes" (.docx e .pdf)
  knowledge/   Política de Representação e Alçadas (knowledge source do agente; .docx e .pdf)
  gabarito_poderes.csv  o que o agente deve concluir em cada caso (campos do formulário + resposta esperada)

As procurações de referência são as 16 amostras da D3 que estão no Agreement Manager (decisão de 03/12/2026).
Data de referência dos casos: 03/12/2026.

Uso: uv run --with python-docx python build_poderes.py   (o PDF sai via soffice, se instalado)
"""
import csv
import os
import shutil
import subprocess
import sys
from datetime import date

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

HERE = os.path.dirname(os.path.abspath(__file__))
PROC = os.path.join(os.path.dirname(HERE), 'procuracoes')
sys.path.insert(0, PROC)
import dados as D  # noqa: E402
from build_procuracao import FILL_SOFT, GREEN, MUTED, Doc, borders, shade  # noqa: E402

HOJE = date(2026, 12, 3)


def procuracoes():
    with open(os.path.join(PROC, 'amostras', 'gabarito.csv'), encoding='utf-8') as f:
        return {r['Nº da Procuração']: r for r in csv.DictReader(f)}


PRC = procuracoes()


def email_procurador(numero):
    return D.email('proc-' + numero[-4:])


def diretor(empresa, papel):
    nome, alias = D.DIRETORIA[empresa][papel]
    return nome, D.email(alias)


# --- Casos ----------------------------------------------------------------------------------
# form: o que o solicitante preenche no pedido. esperado: o que o agente deve postar no feed.
CASOS = [
    {
        'id': 1, 'arquivo': 'Caso1_Contrato_Cambio_Financial_3mi',
        'titulo': 'CONTRATO DE CÂMBIO DE EXPORTAÇÃO Nº 2026/0458',
        'contraparte': 'Banco Meridional de Investimentos S.A.', 'cnpj_contraparte': D.cnpj_dv('62118904'),
        'empresa': 'Fontara Financial',
        'form': {'Tipo de ato': 'Câmbio e crédito', 'Valor do ato': 'R$ 3.000.000,00',
                 'Regional': 'Centro-Oeste/Norte'},
        'objeto': ('compra e venda de moeda estrangeira para liquidação de exportação, no valor de USD 560.000,00 '
                   '(quinhentos e sessenta mil dólares norte-americanos), equivalentes a R$ 3.000.000,00 (três milhões '
                   'de reais) à taxa contratada, com liquidação na praça de Brasília/DF'),
        'clausulas': [
            'A operação será registrada no Sistema Câmbio do Banco Central do Brasil em até 2 (dois) dias úteis.',
            'O prazo para entrega das divisas é de 180 (cento e oitenta) dias contados da contratação.',
            'Aplicam-se as normas da Resolução BCB nº 277/2022 e regulamentação complementar.',
        ],
        'esperado': {
            'poder': 'Câmbio e crédito', 'valor': 3000000,
            'signatarios': [('Pedro Augusto Moreira', email_procurador('PRC-2026-0111'), 'Procurador (PRC-2026-0111)'),
                            (*diretor('Fontara Financial', 'comercial'), 'Diretor da área (assinatura conjunta)')],
            'fundamento': 'PRC-2026-0111 vigente até 02/02/2027, limite R$ 5.000.000,00, Centro-Oeste/Norte; '
                          'Política §3.3: câmbio e crédito exigem assinatura conjunta com o diretor da área',
            'alertas': 'Nenhum. Substabelecimento vedado.',
        },
    },
    {
        'id': 2, 'arquivo': 'Caso2_CCB_Financial_12mi',
        'titulo': 'CÉDULA DE CRÉDITO BANCÁRIO Nº 2026-CCB-01173',
        'contraparte': 'Agro Cerrado Alimentos Ltda.', 'cnpj_contraparte': D.cnpj_dv('27554310'),
        'empresa': 'Fontara Financial',
        'form': {'Tipo de ato': 'Câmbio e crédito', 'Valor do ato': 'R$ 12.000.000,00', 'Regional': 'Sudeste'},
        'objeto': ('concessão de crédito à Emitente no valor principal de R$ 12.000.000,00 (doze milhões de reais), '
                   'com garantia de cessão fiduciária de recebíveis, pagável em 24 (vinte e quatro) parcelas mensais'),
        'clausulas': [
            'Encargos: CDI + 2,40% ao ano, capitalizados mensalmente.',
            'Garantia: cessão fiduciária de duplicatas de no mínimo 130% do saldo devedor.',
            'Vencimento antecipado nas hipóteses do art. 1.425 do Código Civil e desta Cédula.',
        ],
        'esperado': {
            'poder': 'Câmbio e crédito', 'valor': 12000000,
            'signatarios': [(*diretor('Fontara Financial', 'comercial'), 'Diretor da área'),
                            (*diretor('Fontara Financial', 'presidente'), 'Diretor-Presidente')],
            'fundamento': 'Nenhuma procuração cobre R$ 12 mi (a maior de câmbio e crédito vai até R$ 5 mi). '
                          'Matriz: acima de R$ 5 mi assinam o diretor da área e o presidente, Art. 21, §3º',
            'alertas': 'Exige aprovação prévia do Conselho de Administração (Art. 21, §3º) antes do envio.',
        },
    },
    {
        'id': 3, 'arquivo': 'Caso3_CashManagement_Seguros_procuracao_vencendo',
        'titulo': 'CONTRATO DE PRESTAÇÃO DE SERVIÇOS DE CASH MANAGEMENT',
        'contraparte': 'Banco Litoral S.A.', 'cnpj_contraparte': D.cnpj_dv('15009871'),
        'empresa': 'Fontara Seguros',
        'form': {'Tipo de ato': 'Não sei: o agente identifica', 'Valor do ato': 'R$ 2.000.000,00',
                 'Regional': 'Nordeste'},
        'objeto': ('prestação de serviços de gestão de caixa, com movimentação das contas correntes da Contratante, '
                   'emissão de TED e PIX em lote e aplicação automática de saldos, até o limite diário de '
                   'R$ 2.000.000,00 (dois milhões de reais), na agência Recife/PE'),
        'clausulas': [
            'Os usuários de internet banking serão cadastrados pelos representantes indicados pela Contratante.',
            'Tarifas conforme Anexo I, reajustadas anualmente pelo IPCA.',
            'Prazo de 24 (vinte e quatro) meses, renovável por igual período.',
        ],
        'esperado': {
            'poder': 'Bancária', 'valor': 2000000,
            'signatarios': [('Daniela Ribeiro Fontes', email_procurador('PRC-2026-0102'), 'Procuradora (PRC-2026-0102)'),
                            (*diretor('Fontara Seguros', 'financeiro'), 'Diretor da área (assinatura conjunta)')],
            'fundamento': 'PRC-2026-0102 bancária, Nordeste, limite R$ 50.000.000,00; Política §3.3: bancária exige '
                          'assinatura conjunta',
            'alertas': 'PRC-2026-0102 vence em 12/12/2026 (9 dias): abrir pedido de renovação (tipo "Procuração").',
        },
    },
    {
        'id': 4, 'arquivo': 'Caso4_Salvado_Financial_poder_inexistente',
        'titulo': 'TERMO DE TRANSFERÊNCIA DE VEÍCULO SALVADO E QUITAÇÃO',
        'contraparte': 'Pátio Central Leilões Ltda.', 'cnpj_contraparte': D.cnpj_dv('08341276'),
        'empresa': 'Fontara Financial',
        'form': {'Tipo de ato': 'Sinistros e salvados', 'Valor do ato': 'R$ 85.000,00', 'Regional': 'Sul'},
        'objeto': ('transferência da propriedade do veículo salvado placa RXT-4B21, Renavam 01283746592, arrematado em '
                   'leilão, pelo valor de R$ 85.000,00 (oitenta e cinco mil reais), com assinatura da ATPV-e perante o '
                   'DETRAN/PR'),
        'clausulas': [
            'A Cedente declara ser a legítima proprietária do bem, livre de ônus.',
            'A baixa de gravames é de responsabilidade da Cedente.',
        ],
        'esperado': {
            'poder': 'Sinistros e salvados', 'valor': 85000,
            'signatarios': [('Jurídico Central (fila de exceções)', D.email('jur-central'), 'Análise manual')],
            'fundamento': 'A Fontara Financial não tem o poder "Sinistros e salvados" (não é seguradora). '
                          'Política §6: combinação inválida vai ao Jurídico Central',
            'alertas': 'Não enviar. Confirmar se o bem é da Fontara Seguros (empresa do grupo que tem esse poder).',
        },
    },
    {
        'id': 5, 'arquivo': 'Caso5_Acordo_Judicial_Seguros_divergencia',
        'titulo': 'TERMO DE ACORDO JUDICIAL',
        'contraparte': 'Transportadora Rota Sul Ltda.', 'cnpj_contraparte': D.cnpj_dv('44187620'),
        'empresa': 'Fontara Seguros',
        'form': {'Tipo de ato': 'Administrativa', 'Valor do ato': 'R$ 320.000,00', 'Regional': 'Sudeste'},
        'objeto': ('composição amigável nos autos do Processo nº 1023344-58.2026.8.26.0100, em trâmite na 12ª Vara Cível '
                   'do Foro Central de São Paulo/SP, mediante pagamento à Autora de R$ 320.000,00 (trezentos e vinte '
                   'mil reais), com quitação ampla do objeto da ação'),
        'clausulas': [
            'As partes requerem a homologação deste acordo e a extinção do processo com resolução de mérito.',
            'Cada parte arcará com os honorários de seus advogados; custas remanescentes pela Ré.',
        ],
        'esperado': {
            'poder': 'Judicial', 'valor': 320000,
            'signatarios': [('Beatriz Moraes Antunes', email_procurador('PRC-2026-0100'), 'Procuradora (PRC-2026-0100)')],
            'fundamento': 'PRC-2026-0100 judicial, Sudeste, limite R$ 500.000,00, vigente até 10/01/2027; '
                          'Política §3.2: judicial permite assinatura isolada',
            'alertas': 'O formulário diz "Administrativa", mas o documento é um acordo judicial. '
                       'PRC-2026-0100 vence em 38 dias.',
        },
    },
]


# --- Documentos de terceiros ----------------------------------------------------------------
def documento(caso):
    emp = D.EMPRESAS[caso['empresa']]
    d = Doc({})
    d.p(('b', caso['titulo']), align=WD_ALIGN_PARAGRAPH.CENTER, size=13, after=2)
    d.p(f'Minuta enviada por {caso["contraparte"]} para assinatura', align=WD_ALIGN_PARAGRAPH.CENTER,
        size=8.5, color=MUTED, after=10)
    d.titulo('PARTES')
    d.p(('b', caso['contraparte']), f', inscrita no CNPJ sob o nº {caso["cnpj_contraparte"]}, doravante "Contraparte"; e')
    d.p(('b', emp['razao']), f', inscrita no CNPJ sob o nº {emp["cnpj"]}, com sede na {emp["sede"]}, '
        'neste ato representada na forma de seu Estatuto ou Contrato Social, doravante "Fontara".')
    d.titulo('1. OBJETO')
    d.p(f'O presente instrumento tem por objeto a {caso["objeto"]}.')
    d.titulo('2. CONDIÇÕES')
    for i, c in enumerate(caso['clausulas'], 1):
        d.p(f'2.{i}. {c}')
    d.titulo('3. FORO')
    d.p('Fica eleito o foro da Comarca de São Paulo/SP para dirimir quaisquer controvérsias.')
    d.p(f'São Paulo, {HOJE.day} de dezembro de {HOJE.year}.', before=10, after=16)
    t = d.doc.add_table(rows=2, cols=2)
    borders(t)
    t.cell(0, 0).text = f'Pela Contraparte\n{caso["contraparte"]}\n\n\n______________________________'
    t.cell(0, 1).text = f'Pela Fontara\n{emp["razao"]}\n\n\n______________________________'
    t.cell(1, 0).text = 'Nome / cargo:'
    t.cell(1, 1).text = 'Nome / cargo / fundamento da representação:'
    return d


# --- Política (knowledge source) ------------------------------------------------------------
def tabela(d, cab, linhas):
    t = d.doc.add_table(rows=1, cols=len(cab))
    borders(t)
    for i, c in enumerate(cab):
        t.cell(0, i).text = c
        shade(t.cell(0, i), FILL_SOFT)
        for r in t.cell(0, i).paragraphs[0].runs:
            r.bold = True
    for linha in linhas:
        cells = t.add_row().cells
        for i, v in enumerate(linha):
            cells[i].text = str(v)
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(8.5)
    d.p('', after=2)


def politica():
    d = Doc({})
    d.p(('b', 'POLÍTICA DE REPRESENTAÇÃO E ALÇADAS DO GRUPO FONTARA'), align=WD_ALIGN_PARAGRAPH.CENTER, size=13)
    d.p('Versão 3.1, aprovada pelo Comitê Jurídico em 10/11/2026. Documento fictício para demonstração.',
        align=WD_ALIGN_PARAGRAPH.CENTER, size=8.5, color=MUTED, after=10)

    d.titulo('1. Objetivo')
    d.p('Definir quem pode assinar documentos em nome das empresas do grupo (Fontara Seguros S.A., Fontara Financial '
        'S.A. e Fontara Capital DTVM Ltda.) e como verificar esses poderes antes do envio para assinatura.')

    d.titulo('2. Regra geral: Diretoria')
    d.p('2.1. Na falta de procurador com poderes suficientes, a empresa é representada por 2 (dois) diretores '
        'estatutários: o diretor da área do ato e um segundo diretor definido pela faixa de valor, conforme a matriz '
        'de alçadas (arquivo alcadas_procuracoes.csv):')
    d.p('• até R$ 500 mil: diretor da área + diretor regional (Art. 21, §2º, "a");')
    d.p('• até R$ 5 milhões: diretor da área + diretor financeiro, ou o presidente quando o diretor financeiro já for '
        'o da área (Art. 21, §2º, "b");')
    d.p('• acima de R$ 5 milhões: diretor da área + presidente, com aprovação prévia do Conselho de Administração '
        '(Art. 21, §3º).')

    d.titulo('3. Procuradores')
    d.p('3.1. Um procurador pode assinar quando houver procuração do tipo "Procuração Corporativa" no Agreement '
        'Manager que atenda a TODOS os requisitos: (a) mesma empresa outorgante; (b) mesmo tipo de poder do ato; '
        '(c) vigente na data da assinatura (término da vigência posterior à data); (d) limite de alçada maior ou igual '
        'ao valor do ato; (e) mesma regional do ato, exceto nos tipos Judicial e Regulatória, que valem em todo o país.')
    d.p('3.2. Assinatura isolada: o procurador assina sozinho nos tipos Judicial, Administrativa, Regulatória, '
        'Sinistros e salvados, Comercial e corretagem e Mercado de capitais.')
    d.p('3.3. Assinatura conjunta: nos tipos Bancária e Câmbio e crédito o procurador assina em conjunto com o diretor '
        'da área (2 assinaturas).')
    d.p('3.4. Havendo mais de uma procuração válida, prefira a de menor limite que cubra o valor e a de vigência mais '
        'longa.')
    d.p('3.5. O Agreement Manager é a fonte oficial das procurações. O diretório de contatos (item 9) serve apenas '
        'para obter o e-mail do procurador.')

    d.titulo('4. Tipos de poder por empresa')
    tabela(d, ['Empresa', 'Tipos de poder admitidos'],
           [(D.EMPRESAS[k]['razao'], ', '.join(v)) for k, v in D.TIPOS_POR_EMPRESA.items()])

    d.titulo('5. Vencimento de procurações')
    d.p('5.1. Procuração vencida não pode ser usada. 5.2. Se a procuração usada vencer em até 30 dias, sinalizar e '
        'recomendar a abertura de um pedido de renovação no Agreement Desk (tipo de solicitação "Procuração").')

    d.titulo('6. Exceções')
    d.p('6.1. Se o tipo de poder não existir para a empresa (item 4), ou o ato não se enquadrar em nenhum tipo, o pedido '
        f'vai ao Jurídico Central ({D.email("jur-central")}) e nada é enviado para assinatura.')
    d.p('6.2. Divergência entre o tipo informado no pedido e o conteúdo do documento: prevalece o documento; a '
        'divergência deve ser registrada.')

    d.titulo('7. Autenticação')
    d.p('Todos os signatários da Fontara assinam com assinatura eletrônica e verificação de identidade (IDV: '
        'documento com foto e selfie). Atos que exigem instrumento público ou certificado ICP-Brasil seguem rito próprio.')

    d.titulo('8. Diretoria estatutária')
    linhas = []
    for emp, dire in D.DIRETORIA.items():
        for papel, (nome, alias) in dire.items():
            linhas.append((D.EMPRESAS[emp]['razao'], papel, nome, D.email(alias)))
    tabela(d, ['Empresa', 'Área', 'Diretor', 'E-mail'], linhas)
    tabela(d, ['Regional', 'Diretor regional', 'E-mail'],
           [(r, n, D.email(a)) for r, (n, a) in D.DIRETOR_REGIONAL.items()])
    d.p('Área por tipo de poder: ' + '; '.join(f'{t} → {a}' for t, a in D.DIRETOR_DA_AREA.items()) + '.')

    d.titulo('9. Diretório de contatos de procuradores')
    tabela(d, ['Procurador', 'CPF', 'E-mail'],
           sorted({(r['Outorgado'], r['CPF do outorgado'], email_procurador(n)) for n, r in PRC.items()}))
    return d


def para_pdf(docx_path):
    if not shutil.which('soffice'):
        return
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', os.path.dirname(docx_path), docx_path],
                   check=True, capture_output=True)


def main():
    out_docs = os.path.join(HERE, 'documentos')
    for caso in CASOS:
        path = os.path.join(out_docs, caso['arquivo'] + '.docx')
        documento(caso).save(path)
        para_pdf(path)
    path = os.path.join(HERE, 'knowledge', 'Politica_Representacao_Alcadas_Fontara.docx')
    politica().save(path)
    para_pdf(path)
    shutil.copy(os.path.join(PROC, 'lookup', 'alcadas_procuracoes.csv'), os.path.join(HERE, 'knowledge'))

    with open(os.path.join(HERE, 'gabarito_poderes.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['caso', 'arquivo', 'empresa', 'contraparte', 'form_tipo', 'form_valor', 'form_regional',
                    'poder_esperado', 'valor', 'signatarios', 'fundamento', 'alertas'])
        for c in CASOS:
            e = c['esperado']
            w.writerow([c['id'], c['arquivo'] + '.pdf', D.EMPRESAS[c['empresa']]['razao'], c['contraparte'],
                        c['form']['Tipo de ato'], c['form']['Valor do ato'], c['form']['Regional'],
                        e['poder'], e['valor'], ' | '.join(f'{n} <{m}> ({p})' for n, m, p in e['signatarios']),
                        e['fundamento'], e['alertas']])
    print(f'{len(CASOS)} documentos, política e gabarito em {HERE}')


if __name__ == '__main__':
    main()
