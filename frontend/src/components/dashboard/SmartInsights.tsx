import React from 'react'
import { motion } from 'framer-motion'
import { Sparkles, ArrowRight } from 'lucide-react'

export const SmartInsights: React.FC = () => {
  const insights = [
    {
      title: "Padrão de Erro Identificado",
      content: "Você costuma errar questões de 'Crase' no período da noite. Tente revisar este tópico pela manhã.",
      type: "strategic"
    },
    {
      title: "Previsão de Conclusão",
      content: "No ritmo atual, você fechará 100% do edital de SEDES DF em 14 de Julho.",
      type: "prediction"
    }
  ]

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2 mb-4">
        <Sparkles className="w-5 h-5 text-primary animate-pulse" />
        <h3 className="font-bold text-lg">Insights Inteligentes</h3>
      </div>
      
      {insights.map((insight, idx) => (
        <motion.div 
          key={idx}
          initial={{ x: 20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ delay: idx * 0.2 }}
          className="premium-card p-5 bg-gradient-to-r from-primary/5 to-transparent border-l-2 border-l-primary"
        >
          <h4 className="text-sm font-bold text-primary-light mb-2">{insight.title}</h4>
          <p className="text-xs text-white/60 leading-relaxed">{insight.content}</p>
          <button className="flex items-center gap-2 text-[10px] font-bold text-white/40 hover:text-white mt-4 transition-colors uppercase tracking-widest">
            Saiba Mais <ArrowRight className="w-3 h-3" />
          </button>
        </motion.div>
      ))}
    </div>
  )
}
