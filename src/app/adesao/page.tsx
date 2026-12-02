import Image from 'next/image'
import Link from 'next/link'
import AdesaoLab from '@/components/AdesaoLab'

export const metadata = { title: 'Termo de Adesão · Fontara Seguros' }

// Termo de Adesão com branding por parceiro (caso de uso Icatu): brands DocuSign por API, PDF do sistema com âncoras
// ou modelo com cláusulas variáveis, entrega por e-mail/SMS/WhatsApp, SMS Auth e payload da API à vista.
export default function AdesaoPage() {
  return (
    <div className="min-h-screen bg-[#f6f5f1] text-gray-900">
      <header className="bg-fontara-navy">
        <div className="max-w-7xl mx-auto px-4 sm:px-8 h-16 flex items-center gap-6">
          <Link href="/" className="shrink-0 flex items-center gap-3">
            <Image src="/logo.png" alt="Fontara Seguros" width={120} height={40} className="object-contain brightness-0 invert" priority />
            <span className="hidden sm:inline text-[11px] text-white/50 border-l border-white/20 pl-3">Termo de Adesão</span>
          </Link>
          <nav className="ml-auto flex items-center gap-5 text-sm">
            <Link href="/canal" className="text-white/60 hover:text-white">Canal</Link>
            <Link href="/demo" className="text-white/60 hover:text-white">Roteiro</Link>
          </nav>
        </div>
      </header>
      <main className="max-w-7xl mx-auto px-4 sm:px-8 py-10">
        <div className="max-w-3xl mb-10">
          <h1 className="text-3xl font-semibold text-fontara-navy tracking-tight">Termo de Adesão, na marca de quem vende.</h1>
          <p className="text-sm text-gray-600 mt-3 leading-relaxed">
            Escolha a marca, traga o documento do seu sistema (ou use o modelo DocuSign com cláusulas variáveis), defina o canal e a
            autenticação. Tudo por API, sem tela nova para cada parceiro.
          </p>
        </div>
        <AdesaoLab />
      </main>
    </div>
  )
}
