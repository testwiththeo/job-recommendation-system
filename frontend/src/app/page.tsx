"use client";

import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import JobCard from "@/components/JobCard";
import { Search, MapPin, Briefcase, TrendingUp, CheckCircle2 } from "lucide-react";
import Link from "next/link";

export default function Home() {
  return (
    <div className="min-h-screen bg-neutral-gray font-sans text-charcoal flex flex-col">
      <Navbar />

      <main className="flex-grow">
        {/* Hero Section */}
        <section className="relative w-full bg-white overflow-hidden border-b border-gray-100">
          {/* Background Decorative Elements */}
          <div className="absolute top-0 right-0 -mr-20 -mt-20 w-[600px] h-[600px] bg-primary/5 rounded-full blur-3xl pointer-events-none"></div>
          <div className="absolute bottom-0 left-0 -ml-20 -mb-20 w-[500px] h-[500px] bg-blue-100/30 rounded-full blur-3xl pointer-events-none"></div>

          <div className="max-w-7xl mx-auto px-6 md:px-12 py-24 md:py-32 relative z-10">
            <div className="flex flex-col items-center text-center">

              <h1 className="text-4xl md:text-6xl font-extrabold tracking-tight mb-6 leading-tight max-w-4xl animate-fade-in-up" style={{ animationDelay: "0.1s" }}>
                Temukan Karir Impianmu <br className="hidden md:block" />
                Sesuai <span className="text-primary">Keahlianmu</span>
              </h1>

              <p className="text-lg md:text-xl text-gray-500 mb-10 max-w-2xl animate-fade-in-up" style={{ animationDelay: "0.2s" }}>
                Sistem rekomendasi cerdas kami mencocokkan profilmu dengan lebih dari 25.000 lowongan kerja terbaik yang tersedia saat ini.
              </p>

              {/* Search Bar - Glassmorphism Style */}
              <div className="w-full max-w-4xl bg-white/80 backdrop-blur-md p-3 md:p-4 rounded-2xl shadow-xl shadow-blue-900/5 border border-white/50 flex flex-col md:flex-row gap-3 animate-fade-in-up" style={{ animationDelay: "0.3s" }}>
                <div className="flex-1 flex items-center bg-gray-50 rounded-xl px-4 py-3 md:py-0 border border-gray-100 focus-within:border-primary/50 focus-within:ring-2 focus-within:ring-primary/20 transition-all">
                  <Search className="w-5 h-5 text-gray-400 mr-3" />
                  <input
                    type="text"
                    placeholder="Posisi Pekerjaan, Keahlian, atau Perusahaan"
                    className="w-full bg-transparent border-none focus:outline-none text-charcoal placeholder:text-gray-400"
                  />
                </div>

                <div className="flex-1 flex items-center bg-gray-50 rounded-xl px-4 py-3 md:py-0 border border-gray-100 focus-within:border-primary/50 focus-within:ring-2 focus-within:ring-primary/20 transition-all hidden md:flex">
                  <MapPin className="w-5 h-5 text-gray-400 mr-3" />
                  <input
                    type="text"
                    placeholder="Lokasi Pekerjaan (Mis. Jakarta)"
                    className="w-full bg-transparent border-none focus:outline-none text-charcoal placeholder:text-gray-400"
                  />
                </div>

                <button className="bg-primary hover:bg-primary-hover text-white font-medium px-8 py-4 rounded-xl transition-colors shadow-lg shadow-primary/20 whitespace-nowrap">
                  Cari Lowongan
                </button>
              </div>

              {/* Popular Searches */}
              <div className="mt-8 flex flex-wrap items-center justify-center gap-3 animate-fade-in-up" style={{ animationDelay: "0.4s" }}>
                <span className="text-sm text-gray-500 font-medium">Pencarian Populer:</span>
                {["Frontend Developer", "Data Analyst", "UI/UX Designer", "Digital Marketing", "IT Support"].map((tag, idx) => (
                  <Link key={idx} href={`/jobs?q=${tag}`} className="text-sm px-4 py-1.5 rounded-full border border-gray-200 text-gray-600 hover:border-primary hover:text-primary transition-colors bg-white">
                    {tag}
                  </Link>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* Visual Workflow Section */}
        <section className="w-full py-16 md:py-20 bg-neutral-gray relative overflow-hidden">
          <div className="max-w-5xl mx-auto px-6 md:px-12">
            <div className="text-center mb-12">
              <span className="text-primary font-bold text-xs uppercase tracking-wider mb-2 block">Cara Kerja</span>
              <h2 className="text-2xl md:text-3xl font-extrabold text-charcoal mb-3">
                Gimana BKK Bantu Kamu Dapat Kerja?
              </h2>
              <p className="text-gray-500 text-sm max-w-xl mx-auto">
                Hanya dengan 4 langkah mudah, AI kami akan mencocokkan keahlianmu dengan lowongan terbaik yang tersedia.
              </p>
            </div>

            <div className="relative flex flex-col md:flex-row justify-between items-center md:items-start gap-8 md:gap-4">
              
              {/* Connecting Arrows (Hidden on Mobile) */}
              <div className="hidden md:block absolute top-8 left-[18%] right-[18%] h-10 z-0 pointer-events-none">
                {/* Arrow 1 (Upward Arc) */}
                <svg className="absolute left-0 w-[30%] h-full text-blue-200" viewBox="0 0 100 40" preserveAspectRatio="none">
                  <path d="M 10 30 Q 50 -10 95 20" fill="none" stroke="currentColor" strokeWidth="1.5" strokeDasharray="4 4" />
                  <path d="M 88 14 L 96 21 L 87 25" fill="none" stroke="currentColor" strokeWidth="1.5" />
                </svg>
                {/* Arrow 2 (Downward Arc) */}
                <svg className="absolute left-[35%] w-[30%] h-full text-blue-200" viewBox="0 0 100 40" preserveAspectRatio="none">
                  <path d="M 5 20 Q 50 60 95 20" fill="none" stroke="currentColor" strokeWidth="1.5" strokeDasharray="4 4" />
                  <path d="M 88 15 L 96 19 L 89 25" fill="none" stroke="currentColor" strokeWidth="1.5" />
                </svg>
                {/* Arrow 3 (Upward Arc) */}
                <svg className="absolute left-[70%] w-[30%] h-full text-blue-200" viewBox="0 0 100 40" preserveAspectRatio="none">
                  <path d="M 5 20 Q 50 -10 95 20" fill="none" stroke="currentColor" strokeWidth="1.5" strokeDasharray="4 4" />
                  <path d="M 88 14 L 96 21 L 87 25" fill="none" stroke="currentColor" strokeWidth="1.5" />
                </svg>
              </div>

              {/* Step 1 */}
              <div className="flex flex-col items-center text-center z-10 w-full md:w-1/4 mt-4">
                <div className="w-14 h-14 bg-white rounded-full flex items-center justify-center shadow-sm border border-gray-100 mb-3 text-primary">
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                  </svg>
                </div>
                <h3 className="text-sm font-semibold text-charcoal mb-0.5">Daftar Akun</h3>
                <p className="text-xs text-gray-500">Lengkapi profilmu</p>
              </div>

              {/* Step 2 (Highlighted Card) */}
              <div className="flex flex-col items-center text-center z-10 w-full md:w-1/4 -mt-2">
                <div className="bg-white px-5 py-4 rounded-xl shadow-xl shadow-blue-900/5 border border-gray-100 w-full max-w-[170px] flex flex-col items-center">
                  <div className="w-14 h-14 bg-primary rounded-full flex items-center justify-center mb-3 text-white shadow-lg shadow-primary/30">
                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                    </svg>
                  </div>
                  <h3 className="text-sm font-semibold text-charcoal mb-0.5">Unggah Berkas</h3>
                  <p className="text-xs text-gray-500">Upload CV & portofolio</p>
                </div>
              </div>

              {/* Step 3 */}
              <div className="flex flex-col items-center text-center z-10 w-full md:w-1/4 mt-4">
                <div className="w-14 h-14 bg-white rounded-full flex items-center justify-center shadow-sm border border-gray-100 mb-3 text-primary">
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0zM10 7v3m0 0v3m0-3h3m-3 0H7" />
                  </svg>
                </div>
                <h3 className="text-sm font-semibold text-charcoal mb-0.5">AI Matching</h3>
                <p className="text-xs text-gray-500">Pencocokan otomatis</p>
              </div>

              {/* Step 4 */}
              <div className="flex flex-col items-center text-center z-10 w-full md:w-1/4 mt-4">
                <div className="w-14 h-14 bg-white rounded-full flex items-center justify-center shadow-sm border border-gray-100 mb-3 text-primary">
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <h3 className="text-sm font-semibold text-charcoal mb-0.5">Dapat Kerja</h3>
                <p className="text-xs text-gray-500">Raih karir impianmu</p>
              </div>

            </div>
          </div>
        </section>

        {/* Featured Jobs Section with Engaging Copy (PAS Framework) */}
        <section className="w-full py-20 bg-white">
          <div className="max-w-7xl mx-auto px-6 md:px-12">
            <div className="flex flex-col md:flex-row gap-12 items-center">
              
              {/* Copywriting Side */}
              <div className="w-full md:w-1/3">
                <span className="text-primary font-bold text-xs uppercase tracking-wider mb-2 block">Rekomendasi Terkini</span>
                <h2 className="text-3xl md:text-4xl font-extrabold text-charcoal mb-4 leading-tight">
                  Masih Bingung <br/> Mau Kerja Apa?
                </h2>
                
                <div className="space-y-4 text-gray-500 mb-8">
                  <p>
                    Lelah mengirim ratusan lamaran tapi tidak pernah dipanggil? Membaca ribuan kualifikasi loker yang nggak sesuai dengan <em>skill</em> aslimu?
                  </p>
                  <p className="font-medium text-charcoal">
                    Saatnya biarkan AI kami bekerja untukmu.
                  </p>
                  <p>
                    Intip beberapa posisi <em>high-demand</em> yang mungkin sangat pas dengan keahlian emasmu. Tanpa ribet, tingkat <em>match</em> yang akurat, langsung lamar!
                  </p>
                </div>

                <Link 
                  href="/jobs" 
                  className="inline-flex items-center justify-center gap-2 bg-charcoal hover:bg-black text-white font-medium py-3 px-6 rounded-xl transition-colors shadow-lg shadow-black/10"
                >
                  Lihat Semua Lowongan <TrendingUp className="w-4 h-4" />
                </Link>
              </div>

              {/* Job Cards Grid Side */}
              <div className="w-full md:w-2/3 grid grid-cols-1 sm:grid-cols-2 gap-6">
                <JobCard 
                  title="Frontend Web Developer"
                  company="PT. Teknologi Nusantara"
                  location="Jakarta Selatan (Hybrid)"
                  type="Full-time"
                  matchScore={98}
                  tags={["React", "Next.js", "Tailwind CSS"]}
                />
                <JobCard 
                  title="UI/UX Designer"
                  company="Kreatif Studio"
                  location="Bandung, Jawa Barat"
                  type="Full-time"
                  matchScore={92}
                  tags={["Figma", "Prototyping", "User Research"]}
                />
                <JobCard 
                  title="Digital Marketing Specialist"
                  company="Startup Maju Bersama"
                  location="Surabaya (Remote)"
                  type="Contract"
                  matchScore={85}
                  tags={["SEO", "Social Media", "Copywriting"]}
                />
                <JobCard 
                  title="IT Support Specialist"
                  company="Bank Sentral Asia"
                  location="Yogyakarta"
                  type="Full-time"
                  matchScore={79}
                  tags={["Networking", "Troubleshooting", "Hardware"]}
                />
              </div>

            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
