// Termo de Adesão "gerado pelo sistema da seguradora" (variação por âncora da página /adesao).
// Fonte única: o .docx de docs/demos/assets/build_termo_sistema.py (embutido em termoSistemaDocx.ts).
// Preenchemos os {{placeholders}} e tiramos (ou mantemos) o bloco do responsável legal; as âncoras
// (/ass_titular/, /dt_titular/, /rub_titular/, /ass_resp/, /dt_resp/) ficam visíveis em cinza claro.
// O mesmo arquivo é o "baixar exemplo editável" (Word/Google Docs) e o documento enviado em "Usar exemplo";
// a DocuSign converte o .docx sozinha.
import JSZip from 'jszip'
import type { DadosPlano, Pessoa } from './types'
import { TERMO_SISTEMA_DOCX_BASE64 } from './termoSistemaDocx'

export interface TermoSistemaInput {
  titular: Pessoa
  responsavel?: Pessoa
  dados: DadosPlano
  proposta: string
  marca: string
}

const xml = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')

// Início do parágrafo (<w:p> ou <w:p ...>) que contém a posição i; fim é depois do </w:p> seguinte.
function paragraphBounds(doc: string, i: number): [number, number] {
  const start = Math.max(doc.lastIndexOf('<w:p>', i), doc.lastIndexOf('<w:p ', i))
  const end = doc.indexOf('</w:p>', i) + '</w:p>'.length
  return [start, end]
}

function handleBlocks(doc: string, keep: boolean): string {
  for (;;) {
    const a = doc.indexOf('[[RESP_INICIO]]')
    if (a < 0) return doc
    const b = doc.indexOf('[[RESP_FIM]]', a)
    const [aStart, aEnd] = paragraphBounds(doc, a)
    const [bStart, bEnd] = paragraphBounds(doc, b)
    doc = keep
      ? doc.slice(0, aStart) + doc.slice(aEnd, bStart) + doc.slice(bEnd) // só os marcadores saem
      : doc.slice(0, aStart) + doc.slice(bEnd) // o bloco inteiro sai
  }
}

export async function buildTermoSistemaDocx(input: TermoSistemaInput): Promise<Uint8Array> {
  const { titular, responsavel, dados } = input
  const temResp = dados.menor && !!responsavel?.nome
  const valores: Record<string, string> = {
    Marca: input.marca.toUpperCase(),
    Proposta: input.proposta,
    Data: new Date().toLocaleDateString('pt-BR', { timeZone: 'America/Sao_Paulo' }),
    Nome: titular.nome,
    CPF: titular.cpf,
    Nascimento: dados.menor ? '12/03/2012' : '15/06/1985',
    Email: titular.email || '—',
    Celular: titular.celular || '—',
    Menor: dados.menor ? 'Sim' : 'Não',
    RespNome: responsavel?.nome || '',
    RespCPF: responsavel?.cpf || '',
    RespEmail: responsavel?.email || '—',
    RespCelular: responsavel?.celular || '—',
    Produto: dados.produto,
    Regime: dados.regime,
    Contribuicao: dados.contribuicao,
    Cobertura: dados.cobertura ? 'Contratada' : 'Não contratada',
    Capital: dados.cobertura ? 'R$ 100.000,00' : '—',
    PremioRisco: dados.cobertura ? 'R$ 18,40 / mês' : '—',
  }

  const zip = await JSZip.loadAsync(Buffer.from(TERMO_SISTEMA_DOCX_BASE64, 'base64'))
  const parts = Object.keys(zip.files).filter((n) => /^word\/(document|footer\d*|header\d*)\.xml$/.test(n))
  for (const name of parts) {
    let doc = await zip.file(name)!.async('string')
    if (name === 'word/document.xml') doc = handleBlocks(doc, temResp)
    doc = doc.replace(/\{\{(\w+)\}\}/g, (m, k: string) => (k in valores ? xml(valores[k]) : m))
    zip.file(name, doc)
  }
  return zip.generateAsync({ type: 'uint8array', compression: 'DEFLATE' })
}
