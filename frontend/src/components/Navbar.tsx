import Link from "next/link";
import { Briefcase } from "lucide-react";

export default function Navbar() {
  return (
    <nav className="w-full bg-white border-b border-gray-100 py-4 px-6 md:px-12 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2">
          <Briefcase className="w-6 h-6 text-primary" />
          <span className="font-bold text-charcoal text-lg">BKK SMK 1</span>
        </Link>
        
        <div className="hidden md:flex items-center gap-8">
          <Link href="/" className="text-gray-600 hover:text-primary transition-colors font-medium">Beranda</Link>
          <Link href="/jobs" className="text-gray-600 hover:text-primary transition-colors font-medium">Lowongan</Link>
          <Link href="/companies" className="text-gray-600 hover:text-primary transition-colors font-medium">Perusahaan</Link>
          <Link href="/about" className="text-gray-600 hover:text-primary transition-colors font-medium">Tentang</Link>
        </div>

        <div className="flex items-center gap-4">
          <Link 
            href="/login" 
            className="text-primary font-medium hover:text-primary-hover transition-colors px-4 py-2"
          >
            Masuk
          </Link>
          <Link 
            href="/register" 
            className="bg-primary hover:bg-primary-hover text-white font-medium py-2 px-6 rounded-lg transition-colors shadow-sm"
          >
            Daftar
          </Link>
        </div>
      </div>
    </nav>
  );
}
