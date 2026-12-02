// Garante as brands usadas na página /adesao ("Icatu" e "Fontara Seguros"): cria se não existirem e sobe os logos.
// Uso: node scripts/ensure-brands.mjs [--logos]   (lê credenciais do .env.local)
//  - Idempotente: brand que já existe (mesmo nome) não é recriada; cores são atualizadas.
//  - Logos: public/brands/<arquivo>.png (PNG/JPG até 300 KB). Sobe na criação ou sempre que passar --logos.
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import docusign from 'docusign-esign'

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
for (const line of fs.readFileSync(path.join(root, '.env.local'), 'utf8').split('\n')) {
  const m = line.match(/^([A-Z0-9_]+)=(.*)$/)
  if (m && !process.env[m[1]]) process.env[m[1]] = m[2].replace(/^"|"$/g, '')
}
const env = process.env

// Mantenha em sincronia com DEMO_BRANDS em src/lib/docusign/brands.ts
const BRANDS = [
  {
    brandName: 'Icatu',
    brandCompany: 'Icatu Seguros',
    logo: 'public/brands/icatu.png',
    colors: { headerBackground: '#ffffff', headerText: '#1c3157', buttonPrimaryBackground: '#5db847', buttonPrimaryText: '#ffffff' },
  },
  {
    brandName: 'Fontara Seguros',
    brandCompany: 'Fontara Seguros',
    logo: 'public/brands/fontara.png',
    colors: { headerBackground: '#ffffff', headerText: '#0f2044', buttonPrimaryBackground: '#f59e0b', buttonPrimaryText: '#0f2044' },
  },
]

const api = new docusign.ApiClient()
api.setOAuthBasePath(env.DOCUSIGN_AUTH_SERVER || 'account-d.docusign.com')
const key = Buffer.from(env.DOCUSIGN_PRIVATE_KEY.replace(/\\n/g, '\n'))
const tok = await api.requestJWTUserToken(env.DOCUSIGN_INTEGRATION_KEY, env.DOCUSIGN_USER_ID, ['signature', 'impersonation'], key, 3600)
const auth = { Authorization: `Bearer ${tok.body.access_token}` }
const base = `${env.DOCUSIGN_BASE_PATH || 'https://demo.docusign.net/restapi'}/v2.1/accounts/${env.DOCUSIGN_ACCOUNT_ID}`
async function ds(method, p, body) {
  const r = await fetch(base + p, { method, headers: { ...auth, 'Content-Type': 'application/json' }, body: body ? JSON.stringify(body) : undefined })
  const j = await r.json().catch(() => ({}))
  if (!r.ok) throw new Error(`${method} ${p} -> ${r.status} ${JSON.stringify(j)}`)
  return j
}
async function uploadLogo(brandId, file) {
  const abs = path.join(root, file)
  if (!fs.existsSync(abs)) return console.log(`   ! logo ausente: ${file} (salve o arquivo e rode de novo com --logos)`)
  const bytes = fs.readFileSync(abs)
  if (bytes.length > 300 * 1024) throw new Error(`${file} tem ${Math.round(bytes.length / 1024)} KB (máx. 300 KB)`)
  const type = /\.jpe?g$/i.test(file) ? 'image/jpeg' : 'image/png'
  for (const logoType of ['primary', 'secondary', 'email']) {
    const r = await fetch(`${base}/brands/${brandId}/logos/${logoType}`, {
      method: 'PUT',
      headers: { ...auth, 'Content-Type': type, 'Content-Disposition': `form-data; name="file"; filename="${path.basename(file)}"` },
      body: bytes,
    })
    if (!r.ok) throw new Error(`PUT logo ${logoType} -> ${r.status} ${await r.text()}`)
  }
  console.log(`   logo enviado (${file})`)
}

const forceLogos = process.argv.includes('--logos')
const { brands = [] } = await ds('GET', '/brands')
for (const b of BRANDS) {
  const colors = Object.entries(b.colors).map(([name, value]) => ({ name, value }))
  let hit = brands.find((x) => x.brandName === b.brandName)
  if (hit) {
    await ds('PUT', `/brands/${hit.brandId}`, { brandName: b.brandName, brandCompany: b.brandCompany, isOverridingCompanyName: true, colors })
    console.log(`= ${b.brandName}: já existe ${hit.brandId} (cores atualizadas)`)
    if (forceLogos) await uploadLogo(hit.brandId, b.logo)
  } else {
    const res = await ds('POST', '/brands', {
      brandName: b.brandName,
      brandCompany: b.brandCompany,
      isOverridingCompanyName: true,
      brandLanguages: ['pt_BR'],
      defaultBrandLanguage: 'pt_BR',
      colors,
    })
    hit = res.brands[0]
    console.log(`+ ${b.brandName}: criada ${hit.brandId}`)
    await uploadLogo(hit.brandId, b.logo)
  }
}
