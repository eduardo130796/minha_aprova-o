import React from 'react'
import { motion } from 'framer-motion'
import { Trophy } from 'lucide-react'

interface XPProgressProps {
  currentXP: number
  level: number
  nextLevelXP: number
}

export const XPProgress: React.FC<XPProgressProps> = ({ currentXP, level, nextLevelXP }) => {
  const percentage = (currentXP / nextLevelXP) * 100

  return (
    <div className="premium-card p-6 bg-gradient-to-r from-primary/10 to-transparent border-l-4 border-primary">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-full bg-primary flex items-center justify-center shadow-[0_0_20px_rgba(139,92,246,0.4)]">
            <span className="text-xl font-black">{level}</span>
          </div>
          <div>
            <h4 className="font-bold text-white">Nível do Candidato</h4>
            <p className="text-xs text-white/40 uppercase tracking-widest font-bold">Aspirante a Elite</p>
          </div>
        </div>
        <Trophy className="w-6 h-6 text-yellow-500" />
      </div>

      <div className="space-y-2">
        <div className="flex justify-between text-xs font-bold">
          <span className="text-white/60">{currentXP} XP</span>
          <span className="text-white/40">{nextLevelXP} XP para Nv. {level + 1}</span>
        </div>
        <div className="h-2 w-full bg-white/5 rounded-full overflow-hidden">
          <motion.div 
            initial={{ width: 0 }}
            animate={{ width: `${percentage}%` }}
            className="h-full bg-gradient-to-r from-primary to-secondary shadow-[0_0_10px_rgba(139,92,246,0.5)]"
          />
        </div>
      </div>
    </div>
  )
}
