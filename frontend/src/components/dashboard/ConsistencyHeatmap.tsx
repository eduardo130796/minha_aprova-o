import React from 'react'
import { motion } from 'framer-motion'
import { cn } from '../../utils/cn'

export const ConsistencyHeatmap: React.FC = () => {
  // Mock data for the heatmap (last 12 weeks)
  const weeks = Array.from({ length: 12 }, () => 
    Array.from({ length: 7 }, () => Math.floor(Math.random() * 5))
  )

  const getColor = (value: number) => {
    switch (value) {
      case 0: return 'bg-white/5'
      case 1: return 'bg-primary/20'
      case 2: return 'bg-primary/40'
      case 3: return 'bg-primary/70'
      case 4: return 'bg-primary shadow-[0_0_10px_rgba(139,92,246,0.3)]'
      default: return 'bg-white/5'
    }
  }

  return (
    <div className="premium-card p-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="font-bold text-lg">Consistência</h3>
        <div className="flex gap-1">
          {[0, 1, 2, 3, 4].map(v => (
            <div key={v} className={cn("w-3 h-3 rounded-sm", getColor(v))} />
          ))}
        </div>
      </div>
      
      <div className="flex gap-2 overflow-x-auto pb-2 scrollbar-hide">
        {weeks.map((week, widx) => (
          <div key={widx} className="flex flex-col gap-2">
            {week.map((day, didx) => (
              <motion.div
                key={didx}
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ delay: (widx * 7 + didx) * 0.005 }}
                className={cn(
                  "w-3.5 h-3.5 rounded-[3px] transition-all hover:scale-125 cursor-help",
                  getColor(day)
                )}
                title={`Nível de estudo: ${day}`}
              />
            ))}
          </div>
        ))}
      </div>
      <div className="mt-4 flex justify-between text-[10px] font-bold text-white/20 uppercase tracking-widest">
        <span>Março</span>
        <span>Abril</span>
        <span>Maio</span>
      </div>
    </div>
  )
}
