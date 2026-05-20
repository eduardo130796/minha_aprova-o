import React from 'react'
import { motion } from 'framer-motion'
import { AlertTriangle, AlertCircle, Info, ArrowRight } from 'lucide-react'
import { cn } from '../../utils/cn'

interface Risk {
  type: string
  severity: 'high' | 'medium' | 'low'
  target: string
  message: string
  recommendation: string
}

export const RiskAlert: React.FC<{ risks: Risk[] }> = ({ risks }) => {
  if (risks.length === 0) return null

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2 mb-2">
        <AlertTriangle className="w-5 h-5 text-accent-red" />
        <h3 className="font-bold text-lg">Alertas de Risco</h3>
      </div>
      
      {risks.map((risk, idx) => (
        <motion.div 
          key={idx}
          initial={{ x: -20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ delay: idx * 0.1 }}
          className={cn(
            "premium-card p-4 border-l-4 relative overflow-hidden group",
            risk.severity === 'high' ? "border-accent-red bg-accent-red/5" : "border-accent-yellow bg-accent-yellow/5"
          )}
        >
          <div className="flex items-start gap-4">
            <div className={cn(
              "p-2 rounded-lg mt-1",
              risk.severity === 'high' ? "bg-accent-red/20 text-accent-red" : "bg-accent-yellow/20 text-accent-yellow"
            )}>
              {risk.severity === 'high' ? <AlertCircle className="w-4 h-4" /> : <Info className="w-4 h-4" />}
            </div>
            <div className="flex-1">
              <h4 className="font-bold text-sm mb-1">{risk.message}</h4>
              <p className="text-xs text-white/50 leading-relaxed">{risk.recommendation}</p>
            </div>
          </div>
          <button className="absolute bottom-4 right-4 opacity-0 group-hover:opacity-100 transition-opacity">
            <ArrowRight className="w-4 h-4 text-white/40 hover:text-white" />
          </button>
        </motion.div>
      ))}
    </div>
  )
}
