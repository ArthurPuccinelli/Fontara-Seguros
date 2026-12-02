import { NextRequest, NextResponse } from 'next/server'
import { isConfigured, routeErrorResponse } from '@/lib/docusign/auth'
import { DEMO_BRANDS, getBrandLogo, listDemoBrands } from '@/lib/docusign/brands'

export const dynamic = 'force-dynamic'

// GET            -> { brands: [{id, name, slug, colors}], missing: [] }  (brands "Icatu" e "Fontara Seguros")
// GET ?logo=<id>&slug=<slug> -> logo primário da brand na DocuSign; se não houver, o arquivo de public/brands
export async function GET(req: NextRequest) {
  const logo = req.nextUrl.searchParams.get('logo')
  if (logo) {
    const slug = (req.nextUrl.searchParams.get('slug') || '').replace(/[^a-z0-9-]/g, '')
    if (isConfigured() && !logo.startsWith('DEMO-')) {
      const img = await getBrandLogo(logo).catch(() => null)
      if (img) return new NextResponse(img.bytes, { headers: { 'Content-Type': img.type, 'Cache-Control': 'no-store' } })
    }
    return slug ? NextResponse.redirect(new URL(`/brands/${slug}.png`, req.url)) : new NextResponse(null, { status: 404 })
  }
  if (!isConfigured()) return NextResponse.json({ brands: DEMO_BRANDS, missing: [], demo: true })
  try {
    return NextResponse.json(await listDemoBrands())
  } catch (err) {
    return routeErrorResponse(err, 'brands')
  }
}
