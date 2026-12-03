"""Gera agreement-manager-manifest.json (Docusign CLI, `ds agm`) para a demo D3.

Regra: só ADIÇÕES na conta. Namespace, chave do tipo e campos têm prefixo próprio
(C_Proc*, "Procuração – ...") e não referenciam campos custom existentes.
Os exemplos vêm das amostras de TREINO (../amostras/gabarito.csv).

Uso: python3 gen_manifest.py  (depois de build_procuracao.py amostras)
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import dados as D  # noqa: E402

TIPO_NOME = 'Procuração Corporativa'

# rótulo do quadro-resumo -> (key, displayName, fieldType, aiDefinition, dropdown)
CAMPOS = [
    ('Nº da Procuração', 'C_ProcNumero', 'Procuração – Número', 'String',
     "Número de controle da procuração no formato PRC-AAAA-NNNN, que aparece no quadro-resumo ao lado do rótulo "
     "'Nº da Procuração' e no subtítulo do documento. Retornar exatamente como escrito.", None),
    ('Nº do pedido (Agreement Desk)', 'C_ProcPedidoDesk', 'Procuração – Pedido Agreement Desk', 'String',
     "Identificador do pedido no Agreement Desk (formato REQ-NNNN), ao lado do rótulo 'Nº do pedido (Agreement Desk)' "
     "no quadro-resumo. Retornar 'nao informado' se não houver.", None),
    ('Empresa outorgante', 'C_ProcEmpresaOutorgante', 'Procuração – Empresa outorgante', 'Dropdown',
     "Razão social da pessoa jurídica que outorga os poderes (a 'Outorgante'), ao lado do rótulo 'Empresa outorgante' "
     "no quadro-resumo e no início da cláusula 1. OUTORGANTE.",
     [D.EMPRESAS[k]['razao'] for k in D.EMPRESAS]),
    ('CNPJ da outorgante', 'C_ProcCnpjOutorgante', 'Procuração – CNPJ da outorgante', 'String',
     "CNPJ da empresa outorgante no formato NN.NNN.NNN/NNNN-NN, ao lado do rótulo 'CNPJ da outorgante' no quadro-resumo. "
     "Não confundir com o CPF do outorgado.", None),
    ('Tipo de procuração', 'C_ProcTipo', 'Procuração – Tipo', 'Dropdown',
     "Categoria de poderes conferidos, ao lado do rótulo 'Tipo de procuração' no quadro-resumo; também é o título em "
     "negrito do parágrafo de poderes na cláusula 3 (ex.: 'Procuração Bancária.').", D.TIPOS),
    ('Outorgado', 'C_ProcOutorgado', 'Procuração – Outorgado', 'String',
     "Nome completo da pessoa física que recebe os poderes (o 'Outorgado'), ao lado do rótulo 'Outorgado' no "
     "quadro-resumo e no início da cláusula 2. OUTORGADO. Não confundir com os diretores outorgantes.", None),
    ('CPF do outorgado', 'C_ProcCpfOutorgado', 'Procuração – CPF do outorgado', 'String',
     "CPF do outorgado no formato NNN.NNN.NNN-NN, ao lado do rótulo 'CPF do outorgado' no quadro-resumo.", None),
    ('Cargo / qualificação do outorgado', 'C_ProcCargoOutorgado', 'Procuração – Cargo do outorgado', 'String',
     "Cargo ou qualificação profissional do outorgado (ex.: 'Gerente de Tesouraria', 'Advogada, inscrita na OAB/SP "
     "sob o nº ...'), ao lado do rótulo 'Cargo / qualificação do outorgado' no quadro-resumo.", None),
    ('Regional', 'C_ProcRegional', 'Procuração – Regional', 'Dropdown',
     "Regional em que o outorgado está lotado, ao lado do rótulo 'Regional' no quadro-resumo.", D.REGIONAIS),
    ('Limite de alçada', 'C_ProcLimiteAlcada', 'Procuração – Limite de alçada (R$)', 'Number',
     "Valor máximo, em reais, por ato ou operação, ao lado do rótulo 'Limite de alçada' no quadro-resumo e na "
     "cláusula 4. Retornar apenas o número (ex.: 'R$ 5.000.000,00' -> 5000000).", None),
    ('Substabelecimento', 'C_ProcSubstabelecimento', 'Procuração – Substabelecimento', 'Dropdown',
     "Se o outorgado pode substabelecer os poderes, ao lado do rótulo 'Substabelecimento' no quadro-resumo e na "
     "cláusula 5.", list(D.SUBSTABELECIMENTO)),
    ('Diretores outorgantes', 'C_ProcDiretores', 'Procuração – Diretores outorgantes', 'String',
     "Nomes dos dois diretores que assinam pela outorgante, ao lado do rótulo 'Diretores outorgantes' no "
     "quadro-resumo, no formato 'Nome 1 e Nome 2'.", None),
    ('Base estatutária', 'C_ProcBaseEstatutaria', 'Procuração – Base estatutária', 'String',
     "Dispositivo do Estatuto ou Contrato Social que autoriza a outorga, ao lado do rótulo 'Base estatutária' no "
     "quadro-resumo (ex.: 'Art. 21, §2º, alínea \"b\" do Estatuto Social').", None),
]


# Campos do Modelo de documento que a plataforma vinculou ao tipo quando o modelo foi criado
# como "Procuração Corporativa". Declará-los aqui evita que `ds agm upload` os DESVINCULE
# (o dry-run mostrava "21 field associations ... will be removed").
VINCULOS_MODELO = ('NumeroProcuracao RazaoSocial NumeroPedido CnpjOutorgante TipoProcuracao OutorgadoNome '
                   'OutorgadoCpf OutorgadoCargo Regional LimiteValor InicioVigencia TerminoVigencia Substabelecimento '
                   'Outorgante1Nome Outorgante2Nome BaseEstatutaria SedeOutorgante Finalidade PrazoMaxMeses DataEmissao '
                   'SubstabelecimentoTexto').split()


def valor_confirmado(campo_tipo, valor):
    if campo_tipo == 'Number':
        return str(int(float(valor.replace('R$', '').replace('.', '').replace(',', '.').strip())))
    return valor


def main():
    with open(os.path.join(os.path.dirname(HERE), 'amostras', 'gabarito.csv'), encoding='utf-8') as f:
        treino = [r for r in csv.DictReader(f) if r['conjunto'] == 'train']
    fields = []
    for rotulo, key, nome, ftype, definicao, opcoes in CAMPOS:
        exemplos = [{'exampleText': f'QUADRO-RESUMO\n{rotulo} | {r[rotulo]}',
                     'confirmedValue': valor_confirmado(ftype, r[rotulo])} for r in treino[:3]]
        campo = {'key': key, 'displayName': nome, 'category': 'GeneralCategory', 'fieldType': ftype,
                 'customExtractionEnabled': True, 'aiDefinition': definicao, 'examples': {'en': exemplos}}
        if opcoes:
            campo['dropdownOptions'] = [{'name': o} for o in opcoes]
        fields.append(campo)
    manifest = {
        'version': '1.0.0',
        'defaultLocale': 'en',
        'namespace': 'com.fontarafinancial.procuracoes@1.0.0',
        'standardAgreementTypes': [],
        'customAgreementTypes': [{
            'key': 'C_ProcuracaoCorporativa',
            'displayName': TIPO_NOME,
            'aiDefinition': (
                'Instrumento particular de procuração (mandato) pelo qual uma empresa do grupo Fontara (Fontara Seguros '
                'S.A., Fontara Financial S.A. ou Fontara Capital DTVM Ltda.), representada por dois diretores, nomeia '
                'uma pessoa física (Outorgado) como procuradora com poderes específicos (judicial, administrativa, '
                'bancária, regulatória, sinistros e salvados, comercial, câmbio e crédito ou mercado de capitais), '
                'limite de alçada e vigência com data de término. Título "INSTRUMENTO PARTICULAR DE PROCURAÇÃO" e um '
                'QUADRO-RESUMO na primeira página. Os 8 tipos possíveis (rótulo "Tipo de procuração"): Judicial, '
                'Administrativa, Bancária, Regulatória, Sinistros e salvados, Comercial e corretagem, Câmbio e crédito, '
                'Mercado de capitais. Continua sendo uma procuração mesmo quando os poderes autorizam assinar contratos '
                'de câmbio, cédulas de crédito bancário, fianças, cessões fiduciárias, contratos de distribuição ou votar '
                'em assembleias: NÃO classificar como contrato de câmbio, empréstimo, garantia ou distribuição. '
                'Sinônimos: procuração, instrumento de mandato, power of attorney. '
                'Não classificar como procuração um substabelecimento isolado nem um termo de revogação.'),
            'category': 'OtherDocuments',
            'customExtractionEnabled': True,
            'fields': {
                # Campos padrão só referenciados (não alterados) para o alerta de vencimento.
                'additionalStandardFields': ['Effective Date', 'Expiration Date'],
                'customFields': [c[2] for c in CAMPOS] + VINCULOS_MODELO,
            },
            'docs': sorted(r['arquivo'] for r in treino),
        }],
        'fields': fields,
        'metadata': {
            'createdAt': '2026-12-02T00:00:00Z',
            'updatedAt': '2026-12-03T00:00:00Z',
            'version': '1.0.0',
            'author': 'Fontara demo',
            'description': 'Demo D3 Gestão de Procurações: tipo e extrações customizadas (somente adições).',
            'tags': ['fontara', 'procuracoes', 'demo-d3'],
            'lastManifestHash': '',
        },
    }
    out = os.path.join(HERE, 'agreement-manager-manifest.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f'manifest: {len(fields)} campos, tipo "{TIPO_NOME}", {len(treino)} docs de treino -> {out}')


if __name__ == '__main__':
    main()
