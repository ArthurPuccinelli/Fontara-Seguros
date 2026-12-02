// Termo de Adesão da página /adesao.
//  - Variação 'ancora': documento (PDF ou .docx) vindo do "sistema da seguradora" (upload ou exemplo) + tabs por anchorString.
//  - Variação 'modelo': modelo de envelope ligado a um Modelo de documento com cláusulas condicionais.
// Em ambas: brandId no envelope, canal de entrega (embarcado, e-mail, SMS, WhatsApp, e-mail + aviso adicional)
// e autenticação (SMS = Phone Authentication, ou IDV = DocuSign ID Verification, via identityVerification). Todas as chamadas vão para `apiCalls`,
// exibidas na gaveta { } da página.
import { dsFetch, env, type DsFetchOptions } from './auth'
import { toBrPhone } from './esign'
import type { AdesaoRequest, ApiCall, Autenticacao, Canal, Pessoa, TabEncontrada } from '@/lib/adesao/types'
import { clausulasAtivas } from '@/lib/adesao/types'

// Modelo de envelope ligado ao Modelo de documento "Fontara — Termo de Adesão Previdência".
// Vazio = modelo ainda em configuração (a variação 'modelo' fica indisponível).
export const ADESAO_MODELO_TEMPLATE_ID = '4555f2f2-ee91-40ad-a9a8-ab88a056d031'
const ADESAO_MODELO_ROLE = 'Signatário 1'

const ACCOUNT = () => `/v2.1/accounts/${env.accountId}`

// ---------- registro das chamadas (para a gaveta de payload) ----------
function sanitize(v: unknown): unknown {
  if (Array.isArray(v)) return v.map(sanitize)
  if (v && typeof v === 'object') {
    return Object.fromEntries(
      Object.entries(v as Record<string, unknown>).map(([k, x]) =>
        k === 'documentBase64' && typeof x === 'string' ? [k, `<documento em base64, ${Math.round((x.length * 3) / 4 / 1024)} KB>`] : [k, sanitize(x)],
      ),
    )
  }
  return v
}

class Tracer {
  calls: ApiCall[] = []
  async call<T = any>(path: string, opts: DsFetchOptions = {}): Promise<T> {
    const entry: ApiCall = { method: opts.method || 'GET', path: `/restapi${path}`, body: opts.body === undefined ? undefined : sanitize(opts.body) }
    if (opts.query) entry.path += `?${new URLSearchParams(opts.query as Record<string, string>).toString()}`
    this.calls.push(entry)
    try {
      const res = await dsFetch<T>(env.basePath, path, opts)
      entry.status = 200
      entry.response = sanitize(res)
      return res
    } catch (err) {
      entry.status = (err as { status?: number }).status || 500
      entry.response = (err as Error).message
      throw err
    }
  }
}

// ---------- Autenticação: SMS (Phone Authentication) ou IDV (DocuSign ID Verification) ----------
const WORKFLOW_NAMES: Record<Exclude<Autenticacao, 'nenhuma'>, string> = {
  sms: 'Phone Authentication',
  idv: 'DocuSign ID Verification',
}
const workflowCache: Partial<Record<Autenticacao, string>> = {}
async function getAuthWorkflowId(t: Tracer, auth: Exclude<Autenticacao, 'nenhuma'>): Promise<string> {
  if (workflowCache[auth]) return workflowCache[auth]!
  const res: any = await t.call(`${ACCOUNT()}/identity_verification`)
  const wf = (res?.identityVerification || []).find((w: { defaultName?: string }) => w.defaultName === WORKFLOW_NAMES[auth])
  if (!wf) throw new Error(`A conta não tem o fluxo "${WORKFLOW_NAMES[auth]}" habilitado (Admin > Verificação de identidade).`)
  workflowCache[auth] = wf.workflowId as string
  return wf.workflowId as string
}

// ---------- destinatário conforme o canal ----------
function recipient(p: Pessoa, recipientId: string, canal: Canal, clientUserId: string | undefined, auth: { tipo: Autenticacao; workflowId: string } | null) {
  const phoneNumber = toBrPhone(p.celular)
  const s: Record<string, unknown> = { recipientId, routingOrder: '1', name: p.nome }
  switch (canal) {
    case 'embarcado':
      Object.assign(s, { email: p.email, clientUserId })
      break
    case 'email':
      s.email = p.email
      break
    case 'sms':
      Object.assign(s, { deliveryMethod: 'SMS', phoneNumber })
      break
    case 'whatsapp':
      Object.assign(s, { deliveryMethod: 'WhatsApp', phoneNumber })
      break
    case 'email+sms':
      Object.assign(s, { email: p.email, additionalNotifications: [{ secondaryDeliveryMethod: 'SMS', phoneNumber }] })
      break
    case 'email+whatsapp':
      Object.assign(s, { email: p.email, additionalNotifications: [{ secondaryDeliveryMethod: 'WhatsApp', phoneNumber }] })
      break
  }
  if (auth?.tipo === 'sms') {
    s.identityVerification = {
      workflowId: auth.workflowId,
      steps: null,
      inputOptions: [{ name: 'phone_number_list', valueType: 'PhoneNumberList', phoneNumberList: [phoneNumber] }],
    }
  } else if (auth?.tipo === 'idv') {
    s.identityVerification = { workflowId: auth.workflowId, steps: null }
  }
  return s
}

const anchorTab = (anchorString: string, extra: Record<string, string> = {}) => ({
  anchorString,
  anchorUnits: 'pixels',
  anchorXOffset: '0',
  anchorYOffset: '0',
  anchorIgnoreIfNotPresent: 'true',
  ...extra,
})

const TABS_TITULAR = {
  signHereTabs: [anchorTab('/ass_titular/', { anchorYOffset: '-12' })],
  dateSignedTabs: [anchorTab('/dt_titular/', { anchorYOffset: '-2' })],
  initialHereTabs: [anchorTab('/rub_titular/', { anchorYOffset: '-8' })],
}
const TABS_RESP = {
  signHereTabs: [anchorTab('/ass_resp/', { anchorYOffset: '-12' })],
  dateSignedTabs: [anchorTab('/dt_resp/', { anchorYOffset: '-2' })],
}

export interface AdesaoResult {
  envelopeId: string
  signers: { nome: string; email: string; clientUserId?: string }[]
  tabs?: TabEncontrada[]
  clausulas?: string[]
  avisos: string[]
  apiCalls: ApiCall[]
}

export function newProtocolo(): string {
  return `ADS-${new Date().getFullYear()}-${String(Date.now()).slice(-6)}`
}

export interface DocumentoSistema {
  bytes: Uint8Array
  extensao: 'pdf' | 'docx'
}

export async function createAdesaoEnvelope(req: AdesaoRequest, pdf: DocumentoSistema | null, protocolo: string): Promise<AdesaoResult> {
  const t = new Tracer()
  try {
    return await build(t, req, pdf, protocolo)
  } catch (err) {
    // Leva as chamadas feitas até o erro para a gaveta de payload.
    if (err && typeof err === 'object') (err as { apiCalls?: ApiCall[] }).apiCalls = t.calls
    throw err
  }
}

async function build(t: Tracer, req: AdesaoRequest, pdf: DocumentoSistema | null, protocolo: string): Promise<AdesaoResult> {
  const avisos: string[] = []
  const auth = req.autenticacao && req.autenticacao !== 'nenhuma'
    ? { tipo: req.autenticacao, workflowId: await getAuthWorkflowId(t, req.autenticacao) }
    : null
  const embarcado = req.canal === 'embarcado'
  const cid = (p: Pessoa, k: string) => (embarcado ? `adesao-${k}-${(p.email || p.cpf).toLowerCase()}` : undefined)

  const pessoas: { p: Pessoa; id: string; key: string }[] = [{ p: req.titular, id: '1', key: 'tit' }]
  if (req.dados.menor && req.responsavel?.nome) pessoas.push({ p: req.responsavel, id: '2', key: 'resp' })

  const signers = pessoas.map(({ p, id, key }) => recipient(p, id, req.canal, cid(p, key), auth))
  const emailSubject = `Termo de Adesão ${protocolo} — assinatura`
  let envelopeId: string
  let tabs: TabEncontrada[] | undefined
  let clausulas: string[] | undefined

  if (req.variacao === 'ancora') {
    if (!pdf) throw new Error('Envie o documento do sistema ou use o exemplo.')
    signers[0].tabs = TABS_TITULAR
    if (signers[1]) signers[1].tabs = TABS_RESP
    const draft: any = await t.call(`${ACCOUNT()}/envelopes`, {
      method: 'POST',
      body: {
        status: 'created',
        emailSubject,
        brandId: req.brandId,
        documents: [{ documentId: '1', name: `Termo de Adesão ${protocolo}.${pdf.extensao}`, fileExtension: pdf.extensao, documentBase64: Buffer.from(pdf.bytes).toString('base64') }],
        recipients: { signers },
      },
    })
    envelopeId = draft.envelopeId

    // Quais âncoras a DocuSign encontrou no documento (já convertido, se for .docx)? (tabs com âncora ausente não são criados)
    const rec: any = await t.call(`${ACCOUNT()}/envelopes/${envelopeId}/recipients`, { query: { include_tabs: 'true' } })
    tabs = []
    const porSigner = new Map<string, number>()
    for (const s of rec?.signers || []) {
      const papel = s.recipientId === '1' ? 'Titular' : 'Responsável legal'
      const groups: [string, string][] = [['signHereTabs', 'Assinatura'], ['dateSignedTabs', 'Data'], ['initialHereTabs', 'Rubrica']]
      for (const [k, tipo] of groups) {
        for (const tab of s.tabs?.[k] || []) {
          tabs.push({ signatario: papel, tipo, ancora: tab.anchorString || '', pagina: String(tab.pageNumber || '') })
          if (tipo === 'Assinatura') porSigner.set(s.recipientId, (porSigner.get(s.recipientId) || 0) + 1)
        }
      }
    }
    if (!porSigner.get('1')) {
      await t.call(`${ACCOUNT()}/envelopes/${envelopeId}`, { method: 'PUT', body: { status: 'voided', voidedReason: 'Sem âncora de assinatura' } }).catch(() => undefined)
      throw new Error('Nenhuma âncora de assinatura do titular (/ass_titular/) foi encontrada no documento. O envelope não foi enviado.')
    }
    if (signers[1] && !porSigner.get('2')) {
      await t.call(`${ACCOUNT()}/envelopes/${envelopeId}/recipients`, { method: 'DELETE', body: { signers: [{ recipientId: '2' }] } })
      avisos.push('O documento não tem a âncora /ass_resp/: o responsável legal foi retirado do envelope.')
      pessoas.pop()
    }
  } else {
    if (!ADESAO_MODELO_TEMPLATE_ID) throw new Error('O modelo de documento do Termo de Adesão ainda está em configuração.')
    signers[0].roleName = ADESAO_MODELO_ROLE
    // Responsável legal: não é papel do modelo; assina por âncora que só existe quando a cláusula de menor entra.
    if (signers[1]) signers[1].tabs = TABS_RESP
    const draft: any = await t.call(`${ACCOUNT()}/envelopes`, {
      method: 'POST',
      body: {
        status: 'created',
        emailSubject,
        brandId: req.brandId,
        compositeTemplates: [{
          compositeTemplateId: '1',
          serverTemplates: [{ sequence: '1', templateId: ADESAO_MODELO_TEMPLATE_ID }],
          inlineTemplates: [{ sequence: '2', recipients: { signers } }],
        }],
      },
    })
    envelopeId = draft.envelopeId

    const form: any = await t.call(`${ACCOUNT()}/envelopes/${envelopeId}/docGenFormFields`)
    const doc = form?.docGenFormFields?.[0]
    if (!doc?.documentId) throw new Error('Modelo do Termo de Adesão sem campos (docGenFormFields vazio).')
    const d = req.dados
    const valores: Record<string, string> = {
      Protocolo: protocolo,
      Nome: req.titular.nome,
      CPF: req.titular.cpf,
      Produto: d.produto,
      Regime: d.regime,
      Contribuicao: d.contribuicao,
      Menor: d.menor ? 'Sim' : 'Não',
      Cobertura: d.cobertura ? 'Sim' : 'Não',
      ResponsavelLegal: d.menor && req.responsavel ? `${req.responsavel.nome}, CPF ${req.responsavel.cpf}` : '',
      Data: new Date().toLocaleDateString('pt-BR'),
    }
    // Casa pelo label; ignora sufixo entre parênteses ("Produto (PGBL/VGBL)" -> "Produto"), que o editor
    // acrescenta quando já existe na conta um campo de mesmo nome com outra definição.
    const chave = (label: string) => label.replace(/\s*\(.*\)\s*$/, '')
    const list = (doc.docGenFormFieldList as { label: string; name: string }[])
      .filter((f) => valores[chave(f.label)] !== undefined)
      .map((f) => ({ name: f.name, value: valores[chave(f.label)] }))
    await t.call(`${ACCOUNT()}/envelopes/${envelopeId}/docGenFormFields`, {
      method: 'PUT',
      body: { docGenFormFields: [{ documentId: doc.documentId, docGenFormFieldList: list }] },
    })
    clausulas = clausulasAtivas(d)
  }

  await t.call(`${ACCOUNT()}/envelopes/${envelopeId}`, { method: 'PUT', body: { status: 'sent' } })
  return {
    envelopeId,
    signers: pessoas.map(({ p, key }) => ({ nome: p.nome, email: p.email, clientUserId: cid(p, key) })),
    tabs,
    clausulas,
    avisos,
    apiCalls: t.calls,
  }
}

export interface AdesaoStatus {
  status: string
  signers: { nome: string; status: string; canal: string }[]
}

export async function getAdesaoStatus(envelopeId: string): Promise<AdesaoStatus> {
  const e: any = await dsFetch(env.basePath, `${ACCOUNT()}/envelopes/${encodeURIComponent(envelopeId)}`, { query: { include: 'recipients' } })
  return {
    status: e?.status,
    signers: (e?.recipients?.signers || []).map((s: any) => ({ nome: s.name, status: s.status, canal: s.deliveryMethod })),
  }
}
