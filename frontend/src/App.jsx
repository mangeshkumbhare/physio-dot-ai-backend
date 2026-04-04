import React from "react";
import { Activity, ShieldAlert, BookOpen, Layers, Bot, ArrowRight, BrainCircuit, Users } from "lucide-react";

export default function App() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans selection:bg-brand-500 selection:text-white">
      {/* Navigation */}
      <nav className="fixed w-full z-50 bg-slate-950/80 backdrop-blur-md border-b border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-20">
            <div className="flex items-center gap-3 cursor-pointer group">
              <div className="bg-gradient-to-tr from-blue-600 to-indigo-400 p-2.5 rounded-xl group-hover:shadow-[0_0_20px_rgba(79,70,229,0.5)] transition-all">
                <Activity className="h-6 w-6 text-white" />
              </div>
              <span className="font-bold text-2xl tracking-tight bg-gradient-to-r from-blue-400 to-indigo-300 bg-clip-text text-transparent">
                Physio.ai
              </span>
            </div>
            <div className="hidden md:flex space-x-8 text-sm font-medium text-slate-300">
              <a href="#features" className="hover:text-blue-400 transition-colors">Features</a>
              <a href="#how-it-works" className="hover:text-blue-400 transition-colors">How it works</a>
              <a href="#clinical-safety" className="hover:text-blue-400 transition-colors">Clinical Safety</a>
            </div>
            <div className="flex items-center gap-4">
              <button className="hidden md:block text-slate-300 hover:text-white font-medium text-sm transition-colors">Log In</button>
              <button className="bg-white text-slate-900 hover:bg-slate-200 px-5 py-2.5 rounded-full font-semibold text-sm transition-all shadow-[0_0_15px_rgba(255,255,255,0.2)] hover:shadow-[0_0_25px_rgba(255,255,255,0.4)]">
                Launch App
              </button>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative pt-40 pb-20 lg:pt-48 lg:pb-32 overflow-hidden">
        {/* Abstract Background */}
        <div className="absolute inset-0 z-0">
          <div className="absolute top-1/4 left-1/4 w-[500px] h-[500px] bg-blue-600/20 rounded-full blur-[120px]" />
          <div className="absolute top-1/3 right-1/4 w-[400px] h-[400px] bg-indigo-600/20 rounded-full blur-[100px]" />
        </div>

        <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full border border-blue-500/30 bg-blue-500/10 text-blue-300 text-sm font-medium mb-8">
            <span className="flex h-2 w-2 rounded-full bg-blue-400 animate-pulse" />
            LangGraph RAG-based AI Engine Live
          </div>
          <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight mb-8 leading-tight">
            Clinical Knowledge <br className="hidden md:block" />
            <span className="bg-gradient-to-r from-blue-500 via-indigo-400 to-purple-400 bg-clip-text text-transparent">
              Retrieved Instantly
            </span>
          </h1>
          <p className="max-w-2xl mx-auto text-lg md:text-xl text-slate-400 mb-10 leading-relaxed">
            The intelligent assistant for practicing physiotherapists. Decomposes clinical prompts, searches medical textbooks, and generates structured responses with dual explanation layers.
          </p>
          <div className="flex flex-col sm:flex-row justify-center gap-4">
            <button className="group relative inline-flex items-center justify-center gap-2 bg-gradient-to-r from-blue-600 to-indigo-600 px-8 py-4 rounded-full font-bold text-white transition-all hover:scale-105 hover:shadow-[0_0_30px_rgba(79,70,229,0.4)] overflow-hidden">
              <span className="relative z-10">Start Clinical Query</span>
              <ArrowRight className="w-5 h-5 relative z-10 group-hover:translate-x-1 transition-transform" />
            </button>
            <button className="inline-flex items-center justify-center gap-2 bg-slate-800/80 hover:bg-slate-700 px-8 py-4 rounded-full font-bold text-white transition-colors border border-slate-700 hover:border-slate-600">
              View Documentation
            </button>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section id="features" className="py-24 bg-slate-900 border-t border-slate-800 relative z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold mb-4">Precision clinical reasoning</h2>
            <p className="text-slate-400 max-w-2xl mx-auto">Built to think like a physiotherapist and answer like a medical textbook, providing evidence-based insights.</p>
          </div>
          
          <div className="grid md:grid-cols-3 gap-8">
            <FeatureCard 
              icon={<BrainCircuit className="w-8 h-8 text-blue-400" />}
              title="Query Decomposition"
              description="Automatically breaks down complex prompts into 5 clinical dimensions: diagnosis, muscle, rehab, risk, and exercise."
            />
            <FeatureCard 
              icon={<Layers className="w-8 h-8 text-indigo-400" />}
              title="Dual Explanation Layers"
              description="Provides both highly technical textbook answers and simplified patient-friendly explanations simultaneously."
            />
            <FeatureCard 
              icon={<ShieldAlert className="w-8 h-8 text-rose-400" />}
              title="Clinical Safety Node"
              description="Built-in safety gates successfully block medication, surgery, and specific patient diagnostic requests."
            />
          </div>
        </div>
      </section>

      {/* Demo Section */}
      <section className="py-32 relative overflow-hidden">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="bg-gradient-to-b from-slate-900 to-slate-950 border border-slate-800 rounded-3xl p-8 lg:p-12 shadow-2xl relative overflow-hidden">
            <div className="absolute top-0 right-0 w-64 h-64 bg-blue-500/10 rounded-full blur-[80px]" />
            <div className="grid lg:grid-cols-2 gap-12 items-center">
              <div>
                <h3 className="text-3xl font-bold mb-6">Experience the AI</h3>
                <p className="text-slate-400 mb-8 leading-relaxed">
                  Enter a symptom or clinical presentation. Watch as our LangGraph agent synthesizes hybrid search results into an 8-section structured clinical response.
                </p>
                <div className="space-y-4">
                  <div className="flex items-start gap-4">
                    <div className="mt-1 bg-blue-500/20 p-2 rounded-lg"><Bot className="w-5 h-5 text-blue-400" /></div>
                    <div>
                      <h4 className="font-semibold text-slate-200">Hybrid Search</h4>
                      <p className="text-sm text-slate-500">FAISS semantic + BM25 keyword fusion</p>
                    </div>
                  </div>
                  <div className="flex items-start gap-4">
                    <div className="mt-1 bg-indigo-500/20 p-2 rounded-lg"><BookOpen className="w-5 h-5 text-indigo-400" /></div>
                    <div>
                      <h4 className="font-semibold text-slate-200">Source Attribution</h4>
                      <p className="text-sm text-slate-500">Formats section and page references</p>
                    </div>
                  </div>
                </div>
              </div>
              <div className="bg-slate-900 rounded-2xl border border-slate-800 p-6 shadow-xl relative z-10">
                <div className="flex gap-3 mb-6 bg-slate-950 p-2 rounded-xl border border-slate-800/50">
                  <div className="w-3 h-3 rounded-full bg-rose-500" />
                  <div className="w-3 h-3 rounded-full bg-amber-500" />
                  <div className="w-3 h-3 rounded-full bg-emerald-500" />
                </div>
                <div className="space-y-4">
                  <div className="bg-slate-800/50 p-4 rounded-lg rounded-tl-none inline-block border border-slate-700/50 max-w-[85%]">
                    <p className="text-slate-300">Patient presents with post-traumatic knee surgery, ROM 10 degrees, first day of mobilization. What exercises are safe?</p>
                  </div>
                  <div className="flex flex-col items-end">
                    <div className="bg-blue-600/20 border border-blue-500/30 p-4 rounded-lg rounded-tr-none max-w-[90%]">
                      <p className="text-blue-100 mb-4 whitespace-pre-line text-sm leading-relaxed">
                        <strong className="text-blue-300">Section A: Clinical Summary</strong><br/>
                        Initiation of protected ROM is indicated...
                        <br/><br/>
                        <strong className="text-blue-300">Section C: Rehab Plan</strong><br/>
                        1. Isometric Quads (Quad Sets)<br/>
                        2. Ankle Pumps for DVT prevention
                      </p>
                      <div className="mt-3 pt-3 border-t border-blue-500/20 text-xs text-blue-300/70 flex gap-2 items-center">
                        <BookOpen className="w-4 h-4" /> 
                        Orthopaedic Physical Assessment, Magee, p. 742
                      </div>
                    </div>
                  </div>
                </div>
                <div className="mt-6 flex border border-slate-700 rounded-full bg-slate-950 overflow-hidden relative">
                  <input type="text" placeholder="Type clinical scenario..." className="w-full bg-transparent px-6 py-3 text-sm focus:outline-none text-slate-300" disabled />
                  <button className="bg-blue-600 px-4 py-2 m-1 rounded-full text-white hover:bg-blue-500 disabled:opacity-50">
                    <ArrowRight className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-800/50 bg-slate-950 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row justify-between items-center gap-6">
          <div className="flex items-center gap-2">
            <Activity className="w-5 h-5 text-blue-500" />
            <span className="font-bold text-lg text-slate-200">Physio.ai</span>
          </div>
          <p className="text-slate-500 text-sm text-center">
            Designed for educational use by physiotherapy professionals. Not a replacement for clinical judgment.
          </p>
          <div className="flex gap-4">
            <a href="#" className="text-slate-500 hover:text-white transition-colors">Privacy</a>
            <a href="#" className="text-slate-500 hover:text-white transition-colors">Terms</a>
            <a href="#" className="text-slate-500 hover:text-white transition-colors">Guidelines</a>
          </div>
        </div>
      </footer>
    </div>
  );
}

function FeatureCard({ icon, title, description }) {
  return (
    <div className="group bg-slate-800/20 border border-slate-800 p-8 rounded-2xl hover:bg-slate-800/40 transition-all hover:border-slate-700 relative overflow-hidden">
      <div className="absolute top-0 right-0 p-6 opacity-0 group-hover:opacity-10 transition-opacity">
        {icon}
      </div>
      <div className="bg-slate-900/80 w-16 h-16 rounded-2xl flex items-center justify-center mb-6 border border-slate-700/50 group-hover:scale-110 transition-transform shadow-lg">
        {icon}
      </div>
      <h3 className="text-xl font-bold text-slate-200 mb-3">{title}</h3>
      <p className="text-slate-400 leading-relaxed">{description}</p>
    </div>
  );
}
