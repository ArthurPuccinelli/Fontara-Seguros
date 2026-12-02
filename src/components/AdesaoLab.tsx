'use client'

import { useEffect, useMemo, useRef, useState } from 'react'
import { AlertTriangle, Check, FileUp, Loader2 } from 'lucide-react'
import { useAuth } from '@/context/AuthContext'
import { formatCPF, formatPhone } from '@/lib/br'
import { useEmbedMode, type EmbedMode } from '@/lib/embedMode'
import {
  ANCORAS,
  AUTENTICACOES,
  CANAIS,
  clausulasAtivas,
  usaCelular,
  usaEmail,
  type AdesaoRequest,
  type AdesaoResponse,
  type Autenticacao,
  type Canal,
  type DadosPlano,
  type Pessoa,
  type Variacao,
} from '@/lib/adesao/types'
import ApiPayloadDrawer from './ApiPayloadDrawer'
import EmbedShell from './EmbedShell'
import SigningEmbed from './SigningEmbed'

// Termo de Adesão (caso de uso Icatu): marca do envelope (Brands DocuSign) -> documento (PDF/.docx do sistema com
// âncoras, ou modelo DocuSign com cláusulas variáveis) -> signatários -> canal de entrega + SMS Auth -> envio.

interface Brand {
  id: string
  name: string
  slug: string
  colors: Record<string, string>
}

interface Status {
  status?: string
  signers?: { nome: string; status: string; canal: string }[]
}

const STATUS_LABEL: Record<string, string> = {
  created: 'rascunho',
  sent: 'enviado',
  delivered: 'aberto',
  completed: 'assinado',
  signed: 'assinado',
  declined: 'recusado',
  voided: 'anulado',
  autoresponded: 'falha na entrega',
}

const input = 'mt-1 w-full border-b border-gray-300 focus:border-fontara-navy outline-none py-1.5 text-sm bg-transparent'

export default function AdesaoLab() {
  const { profile } = useAuth()
  const [brands, setBrands] = useState<Brand[]>([])
  const [missing, setMissing] = useState<string[]>([])
  const [brandId, setBrandId] = useState('')
  const [brandErro, setBrandErro] = useState('')
  const [modeloDisponivel, setModeloDisponivel] = useState(true)

  const [variacao, setVariacao] = useState<Variacao>('ancora')
  const [file, setFile] = useState<File | null>(null)
  const fileRef = useRef<HTMLInputElement>(null)

  const [titular, setTitular] = useState<Pessoa>({ nome: '', cpf: '', email: '', celular: '' })
  const [responsavel, setResponsavel] = useState<Pessoa>({ nome: 'Maria Silva', cpf: '529.982.240-59', email: '', celular: '' })
  const [dados, setDados] = useState<DadosPlano>({ produto: 'PGBL', regime: 'Regressivo', contribuicao: '500,00', menor: false, cobertura: false })
  const [canal, setCanal] = useState<Canal>('embarcado')
  const [autenticacao, setAutenticacao] = useState<Autenticacao>('nenhuma')
  const [embedMode, setEmbedMode] = useEmbedMode()

  const [fase, setFase] = useState<'form' | 'enviando' | 'resultado'>('form')
  const [erro, setErro] = useState('')
  const [res, setRes] = useState<AdesaoResponse | null>(null)
  const [assinando, setAssinando] = useState<number | null>(null)
  const [assinados, setAssinados] = useState<number[]>([])
  const [status, setStatus] = useState<Status | null>(null)

  useEffect(() => {
    setTitular({ nome: profile.name, cpf: profile.cpf, email: profile.email, celular: profile.phone })
    setResponsavel((r) => ({ ...r, email: r.email || profile.email, celular: r.celular || profile.phone }))
  }, [profile])

  useEffect(() => {
    fetch('/api/docusign/brands')
      .then((r) => r.json())
      .then((d) => {
        if (d.consentUrl) return setBrandErro('Consentimento DocuSign pendente.')
        if (d.error) return setBrandErro(d.error)
        setBrands(d.brands || [])
        setMissing(d.missing || [])
        setBrandId((cur) => cur || d.brands?.[0]?.id || '')
      })
      .catch(() => setBrandErro('Não foi possível carregar as marcas.'))
    fetch('/api/docusign/adesao?config=1')
      .then((r) => r.json())
      .then((d) => setModeloDisponivel(Boolean(d.modeloDisponivel)))
      .catch(() => undefined)
  }, [])

  const brand = brands.find((b) => b.id === brandId)
  const clausulas = useMemo(() => clausulasAtivas(dados), [dados])
  const exemploUrl = () =>
    `/api/docusign/adesao?exemplo=1&marca=${encodeURIComponent(brand?.name || 'Seguradora')}&dados=${encodeURIComponent(
      JSON.stringify({ titular, responsavel: dados.menor ? responsavel : undefined, dados }),
    )}`

  // Polling do status (envio remoto, ou depois da assinatura embarcada)
  useEffect(() => {
    if (fase !== 'resultado' || !res?.envelopeId || res.demo) return
    let stop = false
    const tick = async () => {
      const d = await fetch(`/api/docusign/adesao?status=${res.envelopeId}`).then((r) => r.json()).catch(() => null)
      if (!stop && d && !d.error) setStatus(d)
    }
    tick()
    const t = setInterval(tick, 5000)
    return () => {
      stop = true
      clearInterval(t)
    }
  }, [fase, res])

  async function enviar() {
    setErro('')
    setFase('enviando')
    setStatus(null)
    setAssinados([])
    const payload: AdesaoRequest = {
      variacao,
      brandId,
      canal,
      autenticacao,
      titular,
      responsavel: dados.menor ? responsavel : undefined,
      dados,
      usarExemplo: variacao === 'ancora' && !file,
    }
    const fd = new FormData()
    fd.set('payload', JSON.stringify(payload))
    fd.set('marca', brand?.name || '')
    if (variacao === 'ancora' && file) fd.set('file', file)
    try {
      const r = await fetch('/api/docusign/adesao', { method: 'POST', body: fd })
      const d = (await r.json()) as AdesaoResponse
      if (d.consentUrl) {
        window.location.href = d.consentUrl
        return
      }
      setRes(d)
      if (!r.ok || d.error) throw new Error(d.error || 'Não foi possível enviar o envelope.')
      setFase('resultado')
      if (canal === 'embarcado' && !d.demo) setAssinando(0)
    } catch (e) {
      setErro(e instanceof Error ? e.message : 'Erro ao enviar.')
      setFase('form')
    }
  }

  const podeEnviar =
    !!brandId &&
    !!titular.nome &&
    (!usaEmail(canal) || !!titular.email) &&
    (!(usaCelular(canal) || autenticacao === 'sms') || titular.celular.replace(/\D/g, '').length >= 10) &&
    (!dados.menor || !!responsavel.nome) &&
    (variacao === 'ancora' || modeloDisponivel)

  const signer = assinando !== null ? res?.signers?.[assinando] : undefined

  return (
    <div className="grid lg:grid-cols-12 gap-10">
      {/* ---------------- Formulário ---------------- */}
      <div className="lg:col-span-7 space-y-10">
        <Passo n={1} titulo="Marca do envelope" sub="Brands da conta DocuSign, lidas por API. O e-mail, a tela de assinatura e o botão seguem a marca escolhida.">
          {brandErro && <p className="text-sm text-red-700">{brandErro}</p>}
          {!brands.length && !brandErro && <p className="text-sm text-gray-400 flex items-center gap-2"><Loader2 size={14} className="animate-spin" /> Carregando marcas…</p>}
          <div className="divide-y divide-gray-200 border-y border-gray-200">
            {brands.map((b) => (
              <label key={b.id} className="flex items-center gap-4 py-3 cursor-pointer">
                <input type="radio" name="brand" checked={brandId === b.id} onChange={() => setBrandId(b.id)} className="accent-fontara-navy" />
                <span className="w-28 h-9 flex items-center">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img src={`/api/docusign/brands?logo=${b.id}&slug=${b.slug}`} alt={b.name} className="max-h-9 max-w-full object-contain" />
                </span>
                <span className="text-sm text-gray-900 flex-1">{b.name}</span>
                <span className="flex gap-1" title="Cores da brand">
                  {['headerBackground', 'headerText', 'buttonPrimaryBackground'].map((k) => (
                    <span key={k} className="w-3.5 h-3.5 rounded-full border border-gray-200" style={{ background: b.colors[k] }} />
                  ))}
                </span>
                <span className="font-mono text-[10px] text-gray-400 hidden sm:inline">{b.id.slice(0, 8)}</span>
              </label>
            ))}
          </div>
          {missing.length > 0 && (
            <p className="text-xs text-amber-700 mt-2">Faltando na conta: {missing.join(', ')}. Rode <code>node scripts/ensure-brands.mjs</code>.</p>
          )}
        </Passo>

        <Passo n={2} titulo="Documento" sub="Duas formas de chegar ao mesmo termo.">
          <div className="flex gap-6 border-b border-gray-200 mb-5 text-sm">
            {([
              ['ancora', 'Documento do seu sistema'],
              ['modelo', 'Modelo DocuSign com cláusulas variáveis'],
            ] as [Variacao, string][]).map(([v, l]) => (
              <button
                key={v}
                onClick={() => setVariacao(v)}
                className={`pb-2 -mb-px border-b-2 transition ${variacao === v ? 'border-fontara-navy text-fontara-navy font-medium' : 'border-transparent text-gray-500 hover:text-gray-800'}`}
              >
                {l}
              </button>
            ))}
          </div>

          {variacao === 'ancora' ? (
            <div className="space-y-4">
              <p className="text-sm text-gray-600 leading-relaxed">
                O documento chega pronto do sistema de emissão (PDF ou Word). A DocuSign não conhece o layout: procura os textos-âncora e põe ali assinatura, data e
                rubrica. Âncora ausente é ignorada, então o mesmo envio serve para termos com ou sem responsável legal.
              </p>
              <div className="flex flex-wrap items-center gap-3">
                <button
                  onClick={() => fileRef.current?.click()}
                  className="inline-flex items-center gap-2 text-sm border border-gray-300 rounded px-3 py-1.5 hover:border-fontara-navy"
                >
                  <FileUp size={15} /> {file ? 'Trocar arquivo' : 'Enviar PDF ou .docx'}
                </button>
                <input
                  ref={fileRef}
                  type="file"
                  accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                  className="hidden"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                />
                {file ? (
                  <span className="text-sm text-gray-700">
                    {file.name} <span className="text-gray-400">· {Math.round(file.size / 1024)} KB</span>{' '}
                    <button onClick={() => setFile(null)} className="text-xs text-gray-400 hover:text-red-600 ml-1">remover</button>
                  </span>
                ) : (
                  <span className="text-sm text-gray-500">Sem arquivo: usaremos o termo de exemplo, preenchido com os dados abaixo.</span>
                )}
              </div>
              <div className="flex gap-4 text-xs">
                <a href={exemploUrl()} className="text-fontara-mid hover:underline">Baixar termo de exemplo (.docx editável)</a>
                <span className="text-gray-400">Abra no Word ou no Google Docs, edite à vontade, mantenha as âncoras em cinza e envie aqui.</span>
              </div>
              <div className="border-l-2 border-amber-400 bg-amber-50/60 px-4 py-3">
                <p className="text-xs font-medium text-amber-900 mb-2">O documento precisa conter as âncoras (no exemplo ficam em cinza claro; num sistema real podem ser texto branco):</p>
                <table className="text-xs text-gray-700">
                  <tbody>
                    {ANCORAS.map((a) => (
                      <tr key={a.texto}>
                        <td className="font-mono pr-4 py-0.5">{a.texto}</td>
                        <td className="pr-4">{a.papel}</td>
                        <td className="pr-4">{a.tipo}</td>
                        <td className="text-gray-400">{a.obrigatoria ? 'obrigatória' : 'opcional'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                <p className="text-[11px] text-gray-500 mt-2">Sem <span className="font-mono">/ass_titular/</span> o envio é bloqueado antes de sair (conferido num rascunho).</p>
              </div>
            </div>
          ) : (
            <div className="space-y-3">
              <p className="text-sm text-gray-600 leading-relaxed">
                O texto vive na biblioteca <em>Modelos de documentos</em> da DocuSign. Cada regra liga uma cláusula a um campo; o portal só manda os
                dados. Mudar uma cláusula é editar e publicar o modelo, sem deploy.
              </p>
              {!modeloDisponivel && <p className="text-sm text-amber-700">Modelo em configuração na conta: esta variação fica disponível em breve.</p>}
              <p className="text-xs uppercase tracking-wider text-gray-400 pt-2">Cláusulas que entrarão com os dados abaixo</p>
              <ol className="list-decimal pl-5 text-sm text-gray-800 space-y-1">
                {clausulas.map((c) => <li key={c}>{c}</li>)}
              </ol>
            </div>
          )}
        </Passo>

        <Passo n={3} titulo="Plano e signatários" sub="Pré-preenchido pelo perfil de demo.">
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-x-6 gap-y-4">
            <Campo label="Produto">
              <select value={dados.produto} onChange={(e) => setDados({ ...dados, produto: e.target.value as DadosPlano['produto'] })} className={input}>
                <option>PGBL</option>
                <option>VGBL</option>
              </select>
            </Campo>
            <Campo label="Regime tributário">
              <select value={dados.regime} onChange={(e) => setDados({ ...dados, regime: e.target.value as DadosPlano['regime'] })} className={input}>
                <option>Regressivo</option>
                <option>Progressivo</option>
              </select>
            </Campo>
            <Campo label="Contribuição (R$)">
              <input value={dados.contribuicao} onChange={(e) => setDados({ ...dados, contribuicao: e.target.value })} className={`${input} tabular-nums`} />
            </Campo>
            <div className="flex flex-col justify-end gap-1.5 text-sm text-gray-700">
              <label className="flex items-center gap-2"><input type="checkbox" checked={dados.cobertura} onChange={(e) => setDados({ ...dados, cobertura: e.target.checked })} className="accent-fontara-navy" /> Cobertura de risco</label>
              <label className="flex items-center gap-2"><input type="checkbox" checked={dados.menor} onChange={(e) => setDados({ ...dados, menor: e.target.checked })} className="accent-fontara-navy" /> Proponente menor</label>
            </div>
          </div>
          <PessoaLinha titulo="Titular" p={titular} onChange={setTitular} />
          {dados.menor && <PessoaLinha titulo="Responsável legal" p={responsavel} onChange={setResponsavel} />}
        </Passo>

        <Passo n={4} titulo="Entrega e autenticação" sub="Combinações conferidas na conta em rascunho. SMS e WhatsApp dispensam e-mail.">
          <div className="divide-y divide-gray-200 border-y border-gray-200">
            {CANAIS.map((c) => (
              <div key={c.id} className="py-2.5">
                <label className="flex items-center gap-4 cursor-pointer">
                  <input type="radio" name="canal" checked={canal === c.id} onChange={() => setCanal(c.id)} className="accent-fontara-navy" />
                  <span className="text-sm text-gray-900 w-40">{c.label}</span>
                  <span className="text-xs text-gray-500">{c.detalhe}</span>
                </label>
                {c.id === 'embarcado' && canal === 'embarcado' && (
                  <div className="ml-8 mt-2 flex flex-wrap gap-x-6 gap-y-1" role="radiogroup" aria-label="Formato da assinatura embarcada">
                    {([
                      ['classic', 'Clássica', 'tela completa da DocuSign, com logo e cores da brand'],
                      ['focused', 'Focused View', 'só o documento, integrado à página; botão na cor da brand'],
                    ] as [EmbedMode, string, string][]).map(([m, l, d]) => (
                      <label key={m} className="flex items-baseline gap-2 text-sm cursor-pointer">
                        <input type="radio" name="embedMode" checked={embedMode === m} onChange={() => setEmbedMode(m)} className="accent-fontara-navy" />
                        <span className="text-gray-900">{l}</span>
                        <span className="text-xs text-gray-500">{d}</span>
                      </label>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
          <p className="text-xs uppercase tracking-wider text-gray-400 mt-6 mb-1">Autenticação do signatário</p>
          <div className="divide-y divide-gray-200 border-y border-gray-200">
            {AUTENTICACOES.map((a) => (
              <label key={a.id} className="flex items-center gap-4 py-2.5 cursor-pointer">
                <input type="radio" name="auth" checked={autenticacao === a.id} onChange={() => setAutenticacao(a.id)} className="accent-fontara-navy" />
                <span className="text-sm text-gray-900 w-40 shrink-0">{a.label}</span>
                <span className="text-xs text-gray-500">{a.detalhe}</span>
              </label>
            ))}
          </div>
          <p className="text-[11px] text-gray-400 mt-2">Vale para cada signatário, em qualquer canal, inclusive na assinatura embarcada.</p>
        </Passo>

        <div className="flex items-center gap-4">
          <button
            onClick={enviar}
            disabled={!podeEnviar || fase === 'enviando'}
            className="inline-flex items-center gap-2 bg-fontara-navy text-white text-sm font-medium px-5 py-2.5 rounded disabled:opacity-40"
          >
            {fase === 'enviando' && <Loader2 size={15} className="animate-spin" />}
            {canal === 'embarcado' ? 'Gerar e assinar agora' : 'Gerar e enviar'}
          </button>
          {erro && <p className="text-sm text-red-700 flex items-start gap-1.5"><AlertTriangle size={15} className="shrink-0 mt-0.5" /> {erro}</p>}
        </div>
        {erro && res?.apiCalls?.length ? <ApiPayloadDrawer calls={res.apiCalls} /> : null}
      </div>

      {/* ---------------- Painel ---------------- */}
      <aside className="lg:col-span-5">
        <div className="lg:sticky lg:top-8 space-y-6">
          <BrandPreview brand={brand} />
          {fase === 'resultado' && res && (
            <div className="bg-white border border-gray-200 rounded-lg">
              <div className="flex items-center justify-between px-5 py-3 border-b border-gray-100">
                <p className="text-sm font-medium text-fontara-navy flex items-center gap-2">
                  <Check size={15} /> {res.demo ? 'Simulação (modo demo)' : 'Envelope enviado'}
                </p>
                <ApiPayloadDrawer calls={res.apiCalls || []} />
              </div>
              <dl className="px-5 py-4 grid grid-cols-3 gap-y-2 text-sm">
                <dt className="text-gray-500">Envelope</dt>
                <dd className="col-span-2 font-mono text-xs text-gray-800 break-all">{res.envelopeId}</dd>
                <dt className="text-gray-500">Marca</dt>
                <dd className="col-span-2 text-gray-800">{brands.find((b) => b.id === res.brandId)?.name}</dd>
                <dt className="text-gray-500">Canal</dt>
                <dd className="col-span-2 text-gray-800">{CANAIS.find((c) => c.id === res.canal)?.label}
                  {res.canal === 'embarcado' ? (embedMode === 'focused' ? ' · Focused View' : ' · Clássica') : ''}
                  {autenticacao !== 'nenhuma' ? ` · ${AUTENTICACOES.find((a) => a.id === autenticacao)?.label}` : ''}</dd>
                {status?.status && (
                  <>
                    <dt className="text-gray-500">Status</dt>
                    <dd className="col-span-2 text-gray-800">{STATUS_LABEL[status.status] || status.status}</dd>
                  </>
                )}
              </dl>
              {status?.signers?.length ? (
                <div className="px-5 pb-4">
                  <table className="w-full text-xs">
                    <tbody className="divide-y divide-gray-100">
                      {status.signers.map((s, i) => (
                        <tr key={i}>
                          <td className="py-1.5 text-gray-800">{s.nome}</td>
                          <td className="text-gray-500">{s.canal}</td>
                          <td className="text-right text-gray-800">{STATUS_LABEL[s.status] || s.status}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : null}
              {res.avisos?.map((a) => <p key={a} className="px-5 pb-3 text-xs text-amber-700">{a}</p>)}
              {res.tabs && (
                <div className="px-5 pb-4">
                  <p className="text-[11px] uppercase tracking-wider text-gray-400 mb-1.5">Âncoras encontradas no documento</p>
                  <table className="w-full text-xs">
                    <tbody className="divide-y divide-gray-100">
                      {res.tabs.map((t, i) => (
                        <tr key={i}>
                          <td className="py-1 font-mono text-gray-700">{t.ancora}</td>
                          <td className="text-gray-600">{t.tipo}</td>
                          <td className="text-gray-600">{t.signatario}</td>
                          <td className="text-right text-gray-400">pág. {t.pagina}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
              {res.clausulas && (
                <div className="px-5 pb-4">
                  <p className="text-[11px] uppercase tracking-wider text-gray-400 mb-1.5">Cláusulas no documento</p>
                  <ol className="list-decimal pl-4 text-xs text-gray-700 space-y-1">{res.clausulas.map((c) => <li key={c}>{c}</li>)}</ol>
                </div>
              )}
              {res.canal === 'embarcado' && !res.demo && (
                <div className="px-5 py-3 border-t border-gray-100 flex flex-wrap gap-2">
                  {res.signers?.map((s, i) => (
                    <button
                      key={i}
                      onClick={() => setAssinando(i)}
                      disabled={assinados.includes(i)}
                      className="text-xs border border-gray-300 rounded px-2.5 py-1 hover:border-fontara-navy disabled:opacity-40"
                    >
                      {assinados.includes(i) ? `${s.nome} · assinado` : `Assinar como ${s.nome}`}
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </aside>

      {signer?.clientUserId && res?.envelopeId && (
        <EmbedShell label="Assinatura do Termo de Adesão" onClose={() => setAssinando(null)}>
          <SigningEmbed
            envelopeId={res.envelopeId}
            name={signer.nome}
            email={signer.email}
            clientUserId={signer.clientUserId}
            buttonColor={brand ? { background: brand.colors.buttonPrimaryBackground, text: brand.colors.buttonPrimaryText } : undefined}
            onFinished={() => {
              setAssinados((a) => [...a, assinando!])
              setAssinando(null)
            }}
          />
        </EmbedShell>
      )}
    </div>
  )
}

function Passo({ n, titulo, sub, children }: { n: number; titulo: string; sub?: string; children: React.ReactNode }) {
  return (
    <section>
      <div className="flex items-baseline gap-3 mb-4">
        <span className="text-xs tabular-nums text-gray-400">{String(n).padStart(2, '0')}</span>
        <div>
          <h2 className="text-lg font-semibold text-fontara-navy tracking-tight">{titulo}</h2>
          {sub && <p className="text-xs text-gray-500 mt-0.5">{sub}</p>}
        </div>
      </div>
      {children}
    </section>
  )
}

function Campo({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="block">
      <span className="block text-xs text-gray-500">{label}</span>
      {children}
    </label>
  )
}

function PessoaLinha({ titulo, p, onChange }: { titulo: string; p: Pessoa; onChange: (p: Pessoa) => void }) {
  return (
    <div className="mt-6">
      <p className="text-xs uppercase tracking-wider text-gray-400 mb-1">{titulo}</p>
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-x-6 gap-y-3">
        <Campo label="Nome"><input value={p.nome} onChange={(e) => onChange({ ...p, nome: e.target.value })} className={input} /></Campo>
        <Campo label="CPF"><input value={p.cpf} onChange={(e) => onChange({ ...p, cpf: formatCPF(e.target.value) })} className={`${input} tabular-nums`} /></Campo>
        <Campo label="E-mail"><input value={p.email} onChange={(e) => onChange({ ...p, email: e.target.value })} className={input} /></Campo>
        <Campo label="Celular"><input value={p.celular} onChange={(e) => onChange({ ...p, celular: formatPhone(e.target.value) })} className={`${input} tabular-nums`} /></Campo>
      </div>
    </div>
  )
}

// Prévia de como a tela de assinatura fica com a marca escolhida (cores lidas da brand).
function BrandPreview({ brand }: { brand?: Brand }) {
  if (!brand) return null
  const c = brand.colors
  return (
    <div>
      <p className="text-[11px] uppercase tracking-wider text-gray-400 mb-2">Prévia da assinatura · {brand.name}</p>
      <div className="rounded-lg border border-gray-200 overflow-hidden bg-white shadow-sm">
        <div className="h-12 flex items-center justify-between px-4 border-b border-gray-100" style={{ background: c.headerBackground }}>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={`/api/docusign/brands?logo=${brand.id}&slug=${brand.slug}`} alt="" className="max-h-7 max-w-[120px] object-contain" />
          <span className="text-[11px]" style={{ color: c.headerText }}>Termo de Adesão</span>
        </div>
        <div className="px-4 py-3 flex items-center justify-between bg-gray-50 border-b border-gray-100">
          <span className="text-[11px] text-gray-500">Revise o documento e assine.</span>
          <span className="text-[11px] font-medium px-3 py-1 rounded" style={{ background: c.buttonPrimaryBackground, color: c.buttonPrimaryText }}>
            Concluir
          </span>
        </div>
        <div className="p-5 space-y-2">
          {[90, 75, 82, 60].map((w, i) => <div key={i} className="h-1.5 rounded bg-gray-100" style={{ width: `${w}%` }} />)}
          <div className="pt-3">
            <span className="inline-block text-[10px] font-medium px-2 py-1 rounded border-2 border-dashed" style={{ borderColor: c.buttonPrimaryBackground, color: c.headerText }}>
              Assinar ▸
            </span>
          </div>
        </div>
      </div>
      <p className="text-[11px] text-gray-400 mt-2">Na assinatura Clássica a DocuSign aplica logo e cores da brand; no Focused View, a cor do botão.</p>
    </div>
  )
}
