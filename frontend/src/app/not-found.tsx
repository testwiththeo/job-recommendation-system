import Link from "next/link";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import { SearchX, ArrowLeft, Home } from "lucide-react";

export default function NotFound() {
  return (
    <div className="min-h-screen bg-neutral-gray font-sans text-charcoal flex flex-col">
      <Navbar />

      <main className="flex-grow flex items-center justify-center py-20 px-4">
        <div className="max-w-2xl w-full bg-white rounded-3xl shadow-xl shadow-blue-900/5 border border-gray-100 p-8 md:p-16 text-center relative overflow-hidden">
          {/* Decorative Elements */}
          <div className="absolute top-0 right-0 -mr-16 -mt-16 w-64 h-64 bg-primary/5 rounded-full blur-3xl pointer-events-none"></div>
          <div className="absolute bottom-0 left-0 -ml-16 -mb-16 w-48 h-48 bg-blue-100/30 rounded-full blur-3xl pointer-events-none"></div>

          <div className="relative z-10 flex flex-col items-center">
            <div className="w-24 h-24 bg-blue-50 rounded-full flex items-center justify-center mb-8">
              <SearchX className="w-12 h-12 text-primary" />
            </div>
            
            <h1 className="text-8xl font-extrabold text-transparent bg-clip-text bg-gradient-to-br from-primary to-blue-400 mb-4 tracking-tighter">
              404
            </h1>
            
            <h2 className="text-3xl font-bold mb-4">Halaman Tidak Ditemukan</h2>
            
            <p className="text-gray-500 mb-10 max-w-md mx-auto text-lg">
              Oops! Sepertinya halaman atau lowongan kerja yang Anda cari telah dipindahkan, dihapus, atau memang tidak pernah ada.
            </p>

            <div className="flex flex-col sm:flex-row items-center gap-4 w-full sm:w-auto justify-center">
              <Link 
                href="/" 
                className="w-full sm:w-auto bg-primary hover:bg-primary-hover text-white font-medium py-3 px-6 rounded-xl transition-colors shadow-lg shadow-primary/20 flex items-center justify-center gap-2"
              >
                <Home className="w-5 h-5" />
                Kembali ke Beranda
              </Link>
              <Link 
                href="/jobs" 
                className="w-full sm:w-auto bg-white border-2 border-gray-200 text-charcoal hover:border-primary hover:text-primary font-medium py-3 px-6 rounded-xl transition-colors flex items-center justify-center gap-2"
              >
                <SearchX className="w-5 h-5 hidden" />
                Cari Lowongan
              </Link>
            </div>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
}
