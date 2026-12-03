"""Dados fictícios da demo D3 (Gestão de Procurações): grupo Fontara, matriz de alçadas e poderes.

Tudo é inventado. CPFs/CNPJs têm dígitos verificadores válidos, mas não pertencem a ninguém.
E-mails usam aliases do e-mail de teste autorizado (arthurdocusign+<alias>@gmail.com).
"""

BASE_EMAIL = 'arthurdocusign+{}@gmail.com'


def email(alias):
    return BASE_EMAIL.format(alias)


def cpf_dv(base9):
    d = [int(c) for c in base9]
    s1 = sum(v * w for v, w in zip(d, range(10, 1, -1))) % 11
    d.append(0 if s1 < 2 else 11 - s1)
    s2 = sum(v * w for v, w in zip(d, range(11, 1, -1))) % 11
    d.append(0 if s2 < 2 else 11 - s2)
    c = ''.join(map(str, d))
    return f'{c[:3]}.{c[3:6]}.{c[6:9]}-{c[9:]}'


def cnpj_dv(base8, filial='0001'):
    d = [int(c) for c in base8 + filial]
    w1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    s1 = sum(v * w for v, w in zip(d, w1)) % 11
    d.append(0 if s1 < 2 else 11 - s1)
    s2 = sum(v * w for v, w in zip(d, [6] + w1)) % 11
    d.append(0 if s2 < 2 else 11 - s2)
    c = ''.join(map(str, d))
    return f'{c[:2]}.{c[2:5]}.{c[5:8]}/{c[8:12]}-{c[12:]}'


# --- Grupo econômico -------------------------------------------------------------------------
# chave curta (valor da lista suspensa do Web Form) -> dados da outorgante
EMPRESAS = {
    'Fontara Seguros': {
        'razao': 'Fontara Seguros S.A.',
        'cnpj': cnpj_dv('40871235'),
        'sede': 'Av. Paulista, 1000, 12º andar, Bela Vista, São Paulo/SP, CEP 01310-100',
        'regulador': 'SUSEP',
        'estatuto': 'Estatuto Social da Fontara Seguros S.A., consolidado na AGE de 28/04/2026',
    },
    'Fontara Financial': {
        'razao': 'Fontara Financial S.A.',
        'cnpj': cnpj_dv('33456789'),
        'sede': 'Av. Brigadeiro Faria Lima, 3500, 8º andar, Itaim Bibi, São Paulo/SP, CEP 04538-132',
        'regulador': 'Banco Central do Brasil',
        'estatuto': 'Estatuto Social da Fontara Financial S.A., consolidado na AGE de 15/03/2026',
    },
    'Fontara Capital': {
        'razao': 'Fontara Capital DTVM Ltda.',
        'cnpj': cnpj_dv('51203947'),
        'sede': 'Rua Iguatemi, 192, 5º andar, Itaim Bibi, São Paulo/SP, CEP 01451-010',
        'regulador': 'CVM e Banco Central do Brasil',
        'estatuto': 'Contrato Social da Fontara Capital DTVM Ltda., 9ª alteração consolidada de 02/02/2026',
    },
}

# --- Tipos de procuração e poderes -----------------------------------------------------------
TIPOS = [
    'Judicial',
    'Administrativa',
    'Bancária',
    'Regulatória',
    'Sinistros e salvados',
    'Comercial e corretagem',
    'Câmbio e crédito',
    'Mercado de capitais',
]

TIPOS_POR_EMPRESA = {
    'Fontara Seguros': ['Judicial', 'Administrativa', 'Bancária', 'Regulatória',
                        'Sinistros e salvados', 'Comercial e corretagem'],
    'Fontara Financial': ['Judicial', 'Administrativa', 'Bancária', 'Regulatória', 'Câmbio e crédito'],
    'Fontara Capital': ['Judicial', 'Administrativa', 'Bancária', 'Regulatória', 'Mercado de capitais'],
}

PODERES = {
    'Judicial': (
        'Poderes da cláusula ad judicia et extra para o foro em geral, em qualquer juízo, instância ou tribunal, '
        'podendo propor ações e contestá-las, apresentar recursos, transigir, desistir, firmar acordos, dar e receber '
        'quitação, receber citações e intimações, prestar depoimento pessoal como preposto e praticar todos os demais '
        'atos necessários à defesa dos interesses da Outorgante, observado o limite de alçada deste instrumento.'
    ),
    'Administrativa': (
        'Representar a Outorgante perante a Secretaria Especial da Receita Federal do Brasil, o Instituto Nacional do '
        'Seguro Social (INSS), a Caixa Econômica Federal (FGTS), Secretarias de Fazenda estaduais e Prefeituras '
        'municipais, podendo protocolar requerimentos, obter certidões, apresentar impugnações e recursos '
        'administrativos, aderir a parcelamentos e assinar termos e declarações.'
    ),
    'Bancária': (
        'Movimentar as contas correntes e de investimento de titularidade da Outorgante em instituições financeiras, '
        'podendo emitir e endossar cheques, autorizar transferências, TED e PIX, contratar e resgatar aplicações '
        'financeiras, solicitar extratos e saldos, cadastrar e descadastrar usuários de internet banking, sempre em '
        'conjunto com outro procurador ou diretor e observado o limite de alçada deste instrumento.'
    ),
    'Regulatória': (
        'Representar a Outorgante perante a Superintendência de Seguros Privados (SUSEP), o Banco Central do Brasil e '
        'a Comissão de Valores Mobiliários (CVM), podendo protocolar comunicações, prestar informações periódicas e '
        'eventuais, responder a ofícios, acompanhar processos administrativos sancionadores e assinar termos de '
        'compromisso, excluída a celebração de acordos que importem confissão de infração.'
    ),
    'Sinistros e salvados': (
        'Representar a Outorgante na regulação e liquidação de sinistros, podendo assinar termos de quitação e de '
        'cessão de direitos, receber e transferir a propriedade de veículos e bens salvados perante os DETRANs e '
        'demais órgãos de trânsito, assinar o CRV/ATPV-e, requerer baixa de gravames, representar a Outorgante em '
        'leilões de salvados e firmar acordos de ressarcimento com terceiros.'
    ),
    'Comercial e corretagem': (
        'Negociar e assinar, em nome da Outorgante, contratos de distribuição, termos de parceria com corretores e '
        'estipulantes, propostas comerciais e aditivos de condições de comissionamento, bem como representá-la em '
        'licitações e cotações privadas, podendo apresentar documentos de habilitação e propostas.'
    ),
    'Câmbio e crédito': (
        'Contratar operações de câmbio, de crédito e de garantia em nome da Outorgante, podendo assinar contratos de '
        'câmbio, cédulas de crédito bancário, contratos de fiança e de cessão fiduciária, constituir e liberar '
        'garantias e registrar as operações nos sistemas do Banco Central do Brasil e da B3.'
    ),
    'Mercado de capitais': (
        'Representar a Outorgante e os fundos de investimento por ela administrados ou geridos em assembleias gerais '
        'de cotistas, de debenturistas e de acionistas, podendo exercer o direito de voto conforme a política de voto '
        'vigente, assinar listas de presença, atas e boletins de voto a distância, bem como operar perante a B3 e '
        'custodiantes.'
    ),
}

SUBSTABELECIMENTO = {
    'Permitido com reserva': (
        'É permitido o substabelecimento, no todo ou em parte, sempre com reserva de iguais poderes, devendo o '
        'Outorgado comunicar a Diretoria Jurídica em até 5 (cinco) dias úteis.'
    ),
    'Vedado': 'É vedado o substabelecimento, no todo ou em parte, dos poderes conferidos por este instrumento.',
}

# --- Estrutura de aprovação (matriz de alçadas) -----------------------------------------------
REGIONAIS = ['Sudeste', 'Sul', 'Nordeste', 'Centro-Oeste/Norte']
FAIXAS = ['Até R$ 500 mil', 'Até R$ 5 milhões', 'Acima de R$ 5 milhões']
LIMITE_POR_FAIXA = {
    'Até R$ 500 mil': 'R$ 500.000,00',
    'Até R$ 5 milhões': 'R$ 5.000.000,00',
    'Acima de R$ 5 milhões': 'R$ 50.000.000,00',
}

# Diretores fictícios por empresa. "area" = diretor estatutário responsável pelo tipo de poder.
DIRETORIA = {
    'Fontara Seguros': {
        'presidente': ('Helena Barros Fontes', 'seg-presidente'),
        'financeiro': ('Ricardo Almeida Prado', 'seg-cfo'),
        'juridico': ('Marina Couto Rezende', 'seg-juridico'),
        'operacoes': ('Paulo Henrique Sales', 'seg-sinistros'),
        'comercial': ('Bianca Torres Leal', 'seg-comercial'),
    },
    'Fontara Financial': {
        'presidente': ('Eduardo Nogueira Lins', 'fin-presidente'),
        'financeiro': ('Camila Duarte Viana', 'fin-cfo'),
        'juridico': ('Fábio Monteiro Paz', 'fin-juridico'),
        'operacoes': ('Larissa Campos Reis', 'fin-tesouraria'),
        'comercial': ('Gustavo Rocha Pires', 'fin-credito'),
    },
    'Fontara Capital': {
        'presidente': ('Antônio Vieira Castro', 'cap-presidente'),
        'financeiro': ('Juliana Freitas Mota', 'cap-cfo'),
        'juridico': ('Sérgio Lacerda Brito', 'cap-juridico'),
        'operacoes': ('Patrícia Gomes Arruda', 'cap-gestao'),
        'comercial': ('Renato Siqueira Lopes', 'cap-distribuicao'),
    },
}

DIRETOR_DA_AREA = {
    'Judicial': 'juridico',
    'Administrativa': 'juridico',
    'Bancária': 'financeiro',
    'Regulatória': 'juridico',
    'Sinistros e salvados': 'operacoes',
    'Comercial e corretagem': 'comercial',
    'Câmbio e crédito': 'comercial',
    'Mercado de capitais': 'operacoes',
}

# Diretores regionais (assinam junto com o diretor da área nas alçadas baixas). Iguais no grupo.
DIRETOR_REGIONAL = {
    'Sudeste': ('Fernanda Lima Queiroz', 'dir-sudeste'),
    'Sul': ('Rodrigo Becker Schmitt', 'dir-sul'),
    'Nordeste': ('Tatiane Araújo Melo', 'dir-nordeste'),
    'Centro-Oeste/Norte': ('Marcos Vinícius Rabelo', 'dir-centro-norte'),
}

REVISOR_JURIDICO = {
    'Sudeste': ('Dra. Aline Ventura (Jurídico Societário SP)', 'jur-sudeste'),
    'Sul': ('Dr. Leonardo Kunz (Jurídico Regional Sul)', 'jur-sul'),
    'Nordeste': ('Dra. Priscila Batista (Jurídico Regional NE)', 'jur-nordeste'),
    'Centro-Oeste/Norte': ('Dr. Caio Mendonça (Jurídico Regional CO/N)', 'jur-centro-norte'),
}

PRAZO_BASE = {
    'Judicial': 24, 'Administrativa': 12, 'Bancária': 12, 'Regulatória': 12,
    'Sinistros e salvados': 12, 'Comercial e corretagem': 12, 'Câmbio e crédito': 12, 'Mercado de capitais': 12,
}

SUBST_POR_TIPO = {
    'Judicial': 'Permitido com reserva',
    'Sinistros e salvados': 'Permitido com reserva',
}

ARTIGO_POR_FAIXA = {
    'Até R$ 500 mil': 'Art. 21, §2º, alínea "a"',
    'Até R$ 5 milhões': 'Art. 21, §2º, alínea "b"',
    'Acima de R$ 5 milhões': 'Art. 21, §3º (depende de aprovação do Conselho de Administração)',
}

FALLBACK = {
    'Outorgante1Nome': 'Diretoria Jurídica (revisão manual)',
    'Outorgante1Email': email('jur-central'),
    'Outorgante2Nome': 'Diretoria Jurídica (revisão manual)',
    'Outorgante2Email': email('jur-central'),
    'RevisorJuridicoNome': 'Jurídico Central (fila de exceções)',
    'RevisorJuridicoEmail': email('jur-central'),
    'PrazoMaxMeses': '6',
    'LimiteValor': 'R$ 0,00',
    'PermiteSubstabelecimento': 'Vedado',
    'BaseEstatutaria': 'Combinação fora da matriz de alçadas: exige deliberação da Diretoria',
}


def linha_alcada(empresa, tipo, regional, faixa):
    """Saídas da lookup para uma combinação válida (10 colunas de saída)."""
    dire = DIRETORIA[empresa]
    o1_nome, o1_alias = dire[DIRETOR_DA_AREA[tipo]]
    if faixa == 'Até R$ 500 mil':
        o2_nome, o2_alias = DIRETOR_REGIONAL[regional]
    elif faixa == 'Até R$ 5 milhões':
        o2_nome, o2_alias = dire['financeiro']
        if (o2_nome, o2_alias) == (o1_nome, o1_alias):
            o2_nome, o2_alias = dire['presidente']
    else:
        o2_nome, o2_alias = dire['presidente']
    rev_nome, rev_alias = REVISOR_JURIDICO[regional]
    prazo = PRAZO_BASE[tipo] if faixa != 'Acima de R$ 5 milhões' else 6
    doc_estatuto = 'do Contrato Social' if empresa == 'Fontara Capital' else 'do Estatuto Social'
    return {
        'Outorgante1Nome': o1_nome,
        'Outorgante1Email': email(o1_alias),
        'Outorgante2Nome': o2_nome,
        'Outorgante2Email': email(o2_alias),
        'RevisorJuridicoNome': rev_nome,
        'RevisorJuridicoEmail': email(rev_alias),
        'PrazoMaxMeses': str(prazo),
        'LimiteValor': LIMITE_POR_FAIXA[faixa],
        'PermiteSubstabelecimento': SUBST_POR_TIPO.get(tipo, 'Vedado'),
        'BaseEstatutaria': f'{ARTIGO_POR_FAIXA[faixa]} {doc_estatuto}',
    }
