import React from 'react'
import { motion } from 'framer-motion'
import { Zap, TrendingUp, AlertCircle, Rocket, Brain, BarChart3, Info } from 'lucide-react'
import { ProgressRing } from '../components/dashboard/ProgressRing'
import { ConsistencyHeatmap } from '../components/dashboard/ConsistencyHeatmap'
import { SmartInsights } from '../components/dashboard/SmartInsights'
import { XPProgress } from '../components/dashboard/XPProgress'
import { RiskAlert } from '../components/dashboard/RiskAlert'
import { cn } from '../utils/cn'

export const Dashboard: React.FC = () => {
  // Mocking extended intelligence data with Explainability
  const intelligence = {
    xp: { current: 1240, level: 12, next: 2000 },
    risks: [
      {
        type: 'critical_domain',
        severity: 'high' as const,
        target: 'Atos Administrativos',
        message: 'Domínio crítico em Atos Administrativos (32%).',
        recommendation: 'Focar em questões básicas hoje.',
        details: { domain: 32, questions: 120 }
      },
      {
        type: 'retention_decay',
        severity: 'medium' as const,
        target: 'Crase',
        message: 'Sua retenção em Crase caiu para 48%.',
        recommendation: 'Realize uma revisão rápida.',
        details: { retention: 48, last_studied: '2026-05-10T14:00:00Z' }
      }
    ],
    focus: [
      {
        topic: 'Licitações',
        subject: 'D. Administrativo',
        reason: 'Prioridade Estratégica',
        action: 'Estudo Teórico',
        factors: { domain_impact: 25, retention_impact: 10, importance_impact: 20 }
      },
      {
        topic: 'Concordância',
        subject: 'Português',
        reason: 'Recuperação de Retenção',
        action: 'Revisão e Questões',
        factors: { domain_impact: 5, retention_impact: 35, importance_impact: 10 }
      }
    ]
  }

  const kpis = [
    { label: 'Domínio Estratégico', value: '72%', icon: Brain, color: 'text-primary' },
    { label: 'Streak Ativo', value: '12 dias', icon: Zap, color: 'text-yellow-500' },
    { label: 'Questões (Mês)', value: '840', icon: BarChart3, color: 'text-secondary' },
    { label: 'Riscos Ativos', value: '2', icon: AlertCircle, color: 'text-accent-red' },
  ]

  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: { staggerChildren: 0.1 }
    }
  }

  const item = {
    hidden: { y: 20, opacity: 0 },
    show: { y: 0, opacity: 1 }
  }

  return (
    <motion.div
      variants={container}
      initial="hidden"
      animate="show"
      className="space-y-8 max-w-7xl mx-auto pb-20"
    >
      {/* Top Section: XP & Insights */}
      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <XPProgress currentXP={intelligence.xp.current} level={intelligence.xp.level} nextLevelXP={intelligence.xp.next} />
        <div className="lg:col-span-2 premium-card p-6 flex items-center justify-between bg-gradient-to-r from-background via-white/[0.02] to-background">
          <div className="space-y-1">
            <span className="text-[10px] font-bold text-white/40 uppercase tracking-widest">Resumo de Inteligência</span>
            <p className="text-sm text-white/80 italic">"Seu desempenho em Exatas subiu 12% após mudar o horário de estudo para o turno da manhã."</p>
          </div>
          <button className="premium-button-secondary text-xs">Ver Analytics</button>
        </div>
      </motion.div>

      {/* Hero Section */}
      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 premium-card p-8 bg-gradient-to-br from-primary/20 via-background to-secondary/10 relative group overflow-hidden">
          <div className="absolute -top-24 -right-24 w-96 h-96 bg-primary/20 rounded-full blur-[100px] group-hover:bg-primary/30 transition-all duration-700" />

          <div className="relative z-10 space-y-8">
            <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-primary/10 border border-primary/20 w-fit">
              <Rocket className="w-3 h-3 text-primary" />
              <span className="text-[10px] font-bold text-primary-light uppercase tracking-widest">Sugestão do Coach Inteligente</span>
            </div>

            <div>
              <h2 className="text-5xl font-black tracking-tight leading-tight">
                Foco no que <br />
                <span className="glow-text">realmente importa.</span>
              </h2>
              <p className="text-white/50 mt-6 max-w-xl text-lg leading-relaxed">
                Identificamos uma tendência de queda em <span className="text-white font-bold">Direito Administrativo</span>.
                Sua aprovação depende de manter o equilíbrio em todas as frentes.
              </p>
            </div>

            <div className="flex gap-4 pt-4">
              <button className="premium-button-primary px-8 py-4 text-lg shadow-[0_0_30px_rgba(139,92,246,0.3)]">
                Seguir Plano do Dia
              </button>
              <button className="premium-button-secondary px-8 py-4 text-lg">
                Revisar Fraquezas
              </button>
            </div>
          </div>
        </div>

        <div className="premium-card p-8 flex flex-col items-center justify-center text-center space-y-6 relative overflow-hidden group">
          <ProgressRing progress={42} size={200} />
          <div className="space-y-1">
            <p className="text-sm text-white/60 font-medium">Você concluiu <span className="text-white font-bold">142 de 334</span> tópicos.</p>
            <div className="flex items-center justify-center gap-2 text-[10px] font-bold text-accent-green uppercase tracking-widest">
              <TrendingUp className="w-3 h-3" />
              <span>+2.4% desde ontem</span>
            </div>
          </div>
        </div>
      </motion.div>

      {/* KPI Grid */}
      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {kpis.map((kpi) => (
          <div key={kpi.label} className="premium-card p-6 flex items-center gap-5 hover:border-white/20 transition-all hover:translate-y-[-4px] group">
            <div className={cn("p-4 rounded-2xl bg-white/5 group-hover:scale-110 transition-transform", kpi.color)}>
              <kpi.icon className="w-7 h-7" />
            </div>
            <div>
              <p className="text-[10px] text-white/40 font-black uppercase tracking-[0.2em]">{kpi.label}</p>
              <p className="text-2xl font-black mt-0.5">{kpi.value}</p>
            </div>
          </div>
        ))}
      </motion.div>

      {/* Intelligence Grid */}
      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-8">
          <RiskAlert risks={intelligence.risks} />

          <div className="flex items-center justify-between pt-4">
            <h3 className="text-2xl font-black tracking-tight">Mapa Estratégico</h3>
            <button className="text-xs font-bold text-primary uppercase tracking-widest">Matérias Negligenciadas</button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {['Português', 'D. Administrativo', 'D. Constitucional', 'AFO'].map(sub => (
              <div key={sub} className="premium-card p-5 flex items-center justify-between group cursor-pointer hover:border-primary/40 transition-colors">
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-lg bg-white/5 flex items-center justify-center font-bold">{sub.charAt(0)}</div>
                  <span className="font-bold">{sub}</span>
                </div>
                <div className="text-right">
                  <p className="text-[10px] font-bold text-white/40 uppercase">Precisão</p>
                  <p className="text-sm font-bold text-secondary">82%</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="space-y-8">
          <div className="premium-card p-8 space-y-6">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-lg">Focus of the Day</h3>
              <Zap className="w-5 h-5 text-yellow-500" />
            </div>
            <div className="space-y-6">
              {intelligence.focus.map((f, i) => (
                <div key={i} className="flex gap-4 group cursor-pointer relative">
                  <div className={cn("w-1 rounded-full group-hover:w-2 transition-all", i === 0 ? "bg-accent-red" : "bg-primary")} />
                  <div className="flex-1">
                    <div className="flex items-center justify-between">
                      <p className="font-bold text-sm group-hover:text-primary-light transition-colors">{f.topic}</p>
                      <div className="relative group/info">
                        <Info className="w-3 h-3 text-white/20 cursor-help" />
                        <div className="absolute right-0 bottom-full mb-2 w-48 p-3 bg-background border border-white/10 rounded-xl shadow-2xl opacity-0 invisible group-hover/info:opacity-100 group-hover/info:visible transition-all z-50">
                          <p className="text-[10px] font-bold text-primary mb-2 uppercase tracking-widest">Fatores de Decisão</p>
                          <div className="space-y-1.5">
                            <div className="flex justify-between items-center">
                              <span className="text-[10px] text-white/40">Baixo Domínio</span>
                              <span className="text-[10px] text-accent-red font-bold">+{f.factors.domain_impact}%</span>
                            </div>
                            <div className="flex justify-between items-center">
                              <span className="text-[10px] text-white/40">Risco de Esquecimento</span>
                              <span className="text-[10px] text-accent-yellow font-bold">+{f.factors.retention_impact}%</span>
                            </div>
                            <div className="flex justify-between items-center">
                              <span className="text-[10px] text-white/40">Peso no Edital</span>
                              <span className="text-[10px] text-primary-light font-bold">+{f.factors.importance_impact}%</span>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                    <div className="flex justify-between items-center mt-1">
                      <span className="text-[10px] text-white/40 font-bold uppercase">{f.subject}</span>
                      <span className="text-[10px] text-primary-light font-bold">{f.reason}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
            <button className="w-full premium-button-primary py-3 text-sm font-bold shadow-lg shadow-primary/20">
              Iniciar Foco Selecionado
            </button>
          </div>

          <ConsistencyHeatmap />
          <SmartInsights />
        </div>
      </motion.div>
    </motion.div>
  )
}
