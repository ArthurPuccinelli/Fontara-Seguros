// Brands (eSignature AccountBrands) usadas na página /adesao. As brands são criadas e recebem logo por
// scripts/ensure-brands.mjs; aqui só lemos a lista e o logo.
import { dsFetch, env, getAccessToken } from './auth'

export interface DemoBrand {
  id: string
  name: string
  slug: string // nome do arquivo em public/brands (fallback do logo)
  colors: Record<string, string> // headerBackground, headerText, buttonPrimaryBackground, buttonPrimaryText
}

// Mantenha em sincronia com BRANDS em scripts/ensure-brands.mjs
export const DEMO_BRANDS: DemoBrand[] = [
  {
    id: 'DEMO-icatu',
    name: 'Icatu',
    slug: 'icatu',
    colors: { headerBackground: '#ffffff', headerText: '#1c3157', buttonPrimaryBackground: '#5db847', buttonPrimaryText: '#ffffff' },
  },
  {
    id: 'DEMO-fontara',
    name: 'Fontara Seguros',
    slug: 'fontara',
    colors: { headerBackground: '#ffffff', headerText: '#0f2044', buttonPrimaryBackground: '#f59e0b', buttonPrimaryText: '#0f2044' },
  },
]

export async function listDemoBrands(): Promise<{ brands: DemoBrand[]; missing: string[] }> {
  const res: any = await dsFetch(env.basePath, `/v2.1/accounts/${env.accountId}/brands`)
  const all: any[] = res?.brands || []
  const brands: DemoBrand[] = []
  const missing: string[] = []
  for (const d of DEMO_BRANDS) {
    const b = all.find((x) => x.brandName === d.name)
    if (!b) {
      missing.push(d.name)
      continue
    }
    const colors = Object.fromEntries((b.colors || []).map((c: { name: string; value: string }) => [c.name, c.value]))
    brands.push({ id: b.brandId, name: b.brandName, slug: d.slug, colors })
  }
  return { brands, missing }
}

// Logo primário da brand direto da DocuSign (binário). null se a brand não tiver logo.
export async function getBrandLogo(brandId: string): Promise<{ bytes: ArrayBuffer; type: string } | null> {
  const token = await getAccessToken()
  const url = `${env.basePath}/v2.1/accounts/${env.accountId}/brands/${encodeURIComponent(brandId)}/logos/primary`
  const r = await fetch(url, { headers: { Authorization: `Bearer ${token}` }, cache: 'no-store' })
  if (!r.ok) return null
  const bytes = await r.arrayBuffer()
  if (!bytes.byteLength) return null
  return { bytes, type: r.headers.get('content-type') || 'image/png' }
}
