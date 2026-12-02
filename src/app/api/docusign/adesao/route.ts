import { NextRequest, NextResponse } from 'next/server'
import { isConfigured, isConsentError, errorMessage } from '@/lib/docusign/auth'
import { ADESAO_MODELO_TEMPLATE_ID, createAdesaoEnvelope, getAdesaoStatus, newProtocolo, type DocumentoSistema } from '@/lib/docusign/adesao'
import { buildTermoSistemaDocx } from '@/lib/adesao/termoSistema'
import { clausulasAtivas, usaCelular, usaEmail, type AdesaoRequest, type AdesaoResponse, type ApiCall } from '@/lib/adesao/types'

export const dynamic = 'force-dynamic'

const MAX_DOC = 4 * 1024 * 1024
const DOCX_TYPE = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'

// GET ?exemplo=1[&marca=..&dados=<json>] -> termo de exemplo "do sistema" (.docx editável) com as âncoras
// GET ?status=<envelopeId>                            -> status do envelope por signatário
// GET ?config=1                                       -> { modeloDisponivel }
export async function GET(req: NextRequest) {
  const q = req.nextUrl.searchParams
  if (q.get('config')) return NextResponse.json({ modeloDisponivel: Boolean(ADESAO_MODELO_TEMPLATE_ID) || !isConfigured() })
  const status = q.get('status')
  if (status) {
    if (!isConfigured() || status.startsWith('DEMO-')) return NextResponse.json({ status: 'sent', signers: [], demo: true })
    try {
      return NextResponse.json(await getAdesaoStatus(status))
    } catch (err) {
      return NextResponse.json({ error: errorMessage(err) }, { status: 500 })
    }
  }
  if (q.get('exemplo')) {
    let parsed: Partial<AdesaoRequest> = {}
    try {
      parsed = JSON.parse(q.get('dados') || '{}')
    } catch {}
    const docx = await buildTermoSistemaDocx({
      titular: parsed.titular || { nome: 'João Silva', cpf: '123.456.789-09', email: '', celular: '' },
      responsavel: parsed.responsavel,
      dados: parsed.dados || { produto: 'PGBL', regime: 'Regressivo', contribuicao: '500,00', menor: false, cobertura: false },
      proposta: 'ADS-EXEMPLO',
      marca: q.get('marca') || 'Seguradora',
    })
    return new NextResponse(Buffer.from(docx), {
      headers: { 'Content-Type': DOCX_TYPE, 'Content-Disposition': 'attachment; filename="termo-adesao-exemplo.docx"' },
    })
  }
  return NextResponse.json({ error: 'Parâmetro ausente.' }, { status: 400 })
}

// POST multipart: payload (JSON de AdesaoRequest) + file (PDF ou .docx, opcional) + marca (nome, para o termo de exemplo)
export async function POST(req: NextRequest) {
  const form = await req.formData().catch(() => null)
  let body: AdesaoRequest
  try {
    body = JSON.parse(String(form?.get('payload') || ''))
  } catch {
    return NextResponse.json<AdesaoResponse>({ error: 'Requisição inválida.' }, { status: 400 })
  }
  const { titular, canal } = body
  const erro =
    !body.brandId ? 'Escolha a marca do envelope.'
    : !titular?.nome ? 'Informe o nome do titular.'
    : usaEmail(canal) && !titular.email ? 'Informe o e-mail do titular.'
    : (usaCelular(canal) || body.autenticacao === 'sms') && titular.celular.replace(/\D/g, '').length < 10 ? 'Informe o celular do titular com DDD.'
    : body.dados.menor && !body.responsavel?.nome ? 'Informe o responsável legal.'
    : ''
  if (erro) return NextResponse.json<AdesaoResponse>({ error: erro }, { status: 400 })

  let documento: DocumentoSistema | null = null
  const protocolo = newProtocolo()
  if (body.variacao === 'ancora') {
    const file = form?.get('file')
    if (file && typeof file !== 'string') {
      if (file.size > MAX_DOC) return NextResponse.json<AdesaoResponse>({ error: 'O arquivo passa de 4 MB.' }, { status: 400 })
      const bytes = new Uint8Array(await file.arrayBuffer())
      const magic = Buffer.from(bytes.slice(0, 5)).toString('latin1')
      if (magic === '%PDF-') documento = { bytes, extensao: 'pdf' }
      else if (magic.startsWith('PK') && /\.docx$/i.test(file.name)) documento = { bytes, extensao: 'docx' }
      else return NextResponse.json<AdesaoResponse>({ error: 'Envie um PDF ou um .docx.' }, { status: 400 })
    } else if (body.usarExemplo) {
      documento = {
        extensao: 'docx',
        bytes: await buildTermoSistemaDocx({
          titular,
          responsavel: body.responsavel,
          dados: body.dados,
          proposta: protocolo,
          marca: String(form?.get('marca') || 'Seguradora'),
        }),
      }
    } else {
      return NextResponse.json<AdesaoResponse>({ error: 'Envie o documento do sistema ou use o exemplo.' }, { status: 400 })
    }
  }

  if (!isConfigured() || body.brandId.startsWith('DEMO-')) {
    return NextResponse.json<AdesaoResponse>({
      demo: true,
      envelopeId: `DEMO-${Date.now()}`,
      brandId: body.brandId,
      canal,
      signers: [{ nome: titular.nome, email: titular.email, clientUserId: canal === 'embarcado' ? 'demo' : undefined }],
      clausulas: body.variacao === 'modelo' ? clausulasAtivas(body.dados) : undefined,
      apiCalls: [],
    })
  }

  try {
    const out = await createAdesaoEnvelope(body, documento, protocolo)
    return NextResponse.json<AdesaoResponse>({ ...out, brandId: body.brandId, canal, clientUserId: out.signers[0]?.clientUserId })
  } catch (err) {
    if (isConsentError(err)) return NextResponse.json<AdesaoResponse>({ error: err.message, consentUrl: err.consentUrl }, { status: 401 })
    const apiCalls = (err as { apiCalls?: ApiCall[] }).apiCalls
    console.error('[docusign:adesao]', errorMessage(err))
    return NextResponse.json<AdesaoResponse>({ error: errorMessage(err), apiCalls }, { status: apiCalls ? 422 : 500 })
  }
}
