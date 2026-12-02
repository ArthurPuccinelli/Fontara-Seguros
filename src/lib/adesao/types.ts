// Tipos e regras compartilhados (cliente e servidor) da página /adesao:
// Termo de Adesão com branding por parceiro, documento por âncora ou modelo com cláusulas, canais e SMS Auth.

export type Variacao = 'ancora' | 'modelo'

export type Canal = 'embarcado' | 'email' | 'sms' | 'whatsapp' | 'email+sms' | 'email+whatsapp'

export const CANAIS: { id: Canal; label: string; detalhe: string }[] = [
  { id: 'embarcado', label: 'Assinar agora', detalhe: 'Embarcada, num modal nesta página' },
  { id: 'email', label: 'E-mail', detalhe: 'Link de assinatura por e-mail' },
  { id: 'sms', label: 'SMS', detalhe: 'Link por SMS, sem e-mail' },
  { id: 'whatsapp', label: 'WhatsApp', detalhe: 'Link por WhatsApp, sem e-mail' },
  { id: 'email+sms', label: 'E-mail + SMS', detalhe: 'E-mail com aviso adicional por SMS' },
  { id: 'email+whatsapp', label: 'E-mail + WhatsApp', detalhe: 'E-mail com aviso adicional por WhatsApp' },
]

export type Autenticacao = 'nenhuma' | 'sms' | 'idv'

export const AUTENTICACOES: { id: Autenticacao; label: string; detalhe: string }[] = [
  { id: 'nenhuma', label: 'Nenhuma', detalhe: 'Só o link de assinatura' },
  { id: 'sms', label: 'Código por SMS', detalhe: 'Phone Authentication: código no celular do signatário antes de abrir o documento' },
  { id: 'idv', label: 'Verificação de identidade (IDV)', detalhe: 'Foto do documento (RG, CNH ou passaporte) validada pela DocuSign antes de abrir' },
]

export const usaEmail = (c: Canal) => c === 'embarcado' || c === 'email' || c.startsWith('email+')
export const usaCelular = (c: Canal) => c !== 'embarcado' && c !== 'email'

export interface Pessoa {
  nome: string
  cpf: string
  email: string
  celular: string
}

export interface DadosPlano {
  produto: 'PGBL' | 'VGBL'
  regime: 'Progressivo' | 'Regressivo'
  contribuicao: string // em reais, ex.: "500,00"
  menor: boolean // proponente menor de idade -> responsável legal assina
  cobertura: boolean // cobertura de risco (pecúlio) contratada junto
}

export interface AdesaoRequest {
  variacao: Variacao
  brandId: string
  canal: Canal
  autenticacao: Autenticacao
  titular: Pessoa
  responsavel?: Pessoa // presente quando o proponente é menor
  dados: DadosPlano
  usarExemplo?: boolean // variação 'ancora' sem upload: usa o termo de exemplo (.docx) gerado pelo servidor
}

export interface ApiCall {
  method: string
  path: string
  body?: unknown
  status?: number
  response?: unknown
}

export interface TabEncontrada {
  signatario: string
  tipo: string // Assinatura | Data | Rubrica
  ancora: string
  pagina: string
}

export interface AdesaoResponse {
  envelopeId?: string
  clientUserId?: string
  signers?: { nome: string; email: string; clientUserId?: string }[]
  brandId?: string
  canal?: Canal
  tabs?: TabEncontrada[]
  clausulas?: string[]
  avisos?: string[]
  apiCalls?: ApiCall[]
  demo?: boolean
  error?: string
  consentUrl?: string
}

// Âncoras que o documento do sistema precisa conter (visíveis ou em texto branco, tanto faz).
export const ANCORAS = [
  { texto: '/ass_titular/', papel: 'Titular', tipo: 'Assinatura', obrigatoria: true },
  { texto: '/dt_titular/', papel: 'Titular', tipo: 'Data', obrigatoria: false },
  { texto: '/rub_titular/', papel: 'Titular', tipo: 'Rubrica', obrigatoria: false },
  { texto: '/ass_resp/', papel: 'Responsável legal', tipo: 'Assinatura', obrigatoria: false },
  { texto: '/dt_resp/', papel: 'Responsável legal', tipo: 'Data', obrigatoria: false },
] as const

// Cláusulas variáveis do modelo DocuSign (variação 'modelo'). Uma regra simples por campo:
// o editor de Modelos de documentos não aceita condição composta.
export function clausulasAtivas(d: DadosPlano): string[] {
  const out = [
    d.produto === 'PGBL'
      ? 'Tributação PGBL: contribuições dedutíveis até 12% da renda bruta; IR sobre o valor total resgatado.'
      : 'Tributação VGBL: sem dedução no IR; imposto apenas sobre os rendimentos no resgate.',
    d.regime === 'Regressivo'
      ? 'Regime regressivo: alíquota de 35% a 10%, decrescente conforme o prazo de cada contribuição (irretratável).'
      : 'Regime progressivo: tabela do IR de pessoa física, com retenção de 15% na fonte no resgate.',
  ]
  if (d.menor) out.push('Proponente menor de idade: o responsável legal assina e responde pelo plano até a maioridade.')
  if (d.cobertura) out.push('Cobertura de risco (pecúlio por morte) contratada junto ao plano, com carência de 24 meses para suicídio.')
  return out
}
