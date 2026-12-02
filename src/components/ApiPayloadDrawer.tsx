'use client'

import { useState } from 'react'
import { Braces, X } from 'lucide-react'
import type { ApiCall } from '@/lib/adesao/types'

// Botão discreto { } que abre, à direita, as chamadas à API eSignature feitas pelo portal
// (método, path, body enviado e resposta resumida). Base64 de documentos vem truncado pelo servidor.
export default function ApiPayloadDrawer({ calls }: { calls: ApiCall[] }) {
  const [open, setOpen] = useState(false)
  const [sel, setSel] = useState(0)
  if (!calls.length) return null
  const c = calls[Math.min(sel, calls.length - 1)]

  return (
    <>
      <button
        onClick={() => setOpen(true)}
        title="Ver chamadas à API"
        aria-label="Ver chamadas à API"
        className="inline-flex items-center gap-1 text-[11px] text-gray-400 hover:text-gray-700 transition"
      >
        <Braces size={14} />
        <span className="tabular-nums">{calls.length}</span>
      </button>
      {open && (
        <div className="fixed inset-0 z-50 flex justify-end bg-black/30" onClick={() => setOpen(false)}>
          <aside
            className="w-full max-w-2xl h-full bg-[#0d1117] text-gray-200 flex flex-col shadow-2xl"
            onClick={(e) => e.stopPropagation()}
            aria-label="Chamadas à API"
          >
            <div className="flex items-center justify-between px-5 h-12 border-b border-white/10">
              <p className="text-xs uppercase tracking-wider text-gray-400">eSignature REST API · {calls.length} chamadas</p>
              <button onClick={() => setOpen(false)} aria-label="Fechar" className="text-gray-400 hover:text-white">
                <X size={16} />
              </button>
            </div>
            <ol className="border-b border-white/10 max-h-56 overflow-y-auto">
              {calls.map((x, i) => (
                <li key={i}>
                  <button
                    onClick={() => setSel(i)}
                    className={`w-full text-left px-5 py-2 font-mono text-[12px] flex gap-3 ${i === sel ? 'bg-white/10 text-white' : 'text-gray-400 hover:bg-white/5'}`}
                  >
                    <span className="w-6 text-gray-500 tabular-nums">{i + 1}</span>
                    <span className={`w-14 ${x.method === 'GET' ? 'text-sky-400' : x.method === 'DELETE' ? 'text-red-400' : 'text-amber-300'}`}>{x.method}</span>
                    <span className="truncate flex-1">{x.path.replace(/^\/restapi\/v2\.1\/accounts\/[^/]+/, '…')}</span>
                    <span className={`tabular-nums ${x.status && x.status >= 400 ? 'text-red-400' : 'text-emerald-400'}`}>{x.status}</span>
                  </button>
                </li>
              ))}
            </ol>
            <div className="flex-1 overflow-y-auto px-5 py-4 space-y-4 font-mono text-[12px] leading-relaxed">
              <p className="break-all text-gray-300">
                <span className="text-amber-300">{c.method}</span> {c.path}
              </p>
              {c.body !== undefined && (
                <section>
                  <p className="text-[10px] uppercase tracking-wider text-gray-500 mb-1">Request body</p>
                  <pre className="whitespace-pre-wrap break-all text-gray-200">{JSON.stringify(c.body, null, 2)}</pre>
                </section>
              )}
              <section>
                <p className="text-[10px] uppercase tracking-wider text-gray-500 mb-1">Resposta · {c.status}</p>
                <pre className="whitespace-pre-wrap break-all text-gray-400">
                  {typeof c.response === 'string' ? c.response : JSON.stringify(c.response, null, 2)}
                </pre>
              </section>
            </div>
          </aside>
        </div>
      )}
    </>
  )
}
