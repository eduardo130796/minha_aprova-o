import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronDown, CheckCircle2, Circle, AlertTriangle } from 'lucide-react'
import { cn } from '../../utils/cn'

interface Topic {
  id: number
  name: string
  progress: number
  status: 'not_started' | 'studying' | 'reviewing' | 'mastered' | 'critical'
}

interface SubjectProps {
  name: string
  progress: number
  topics: Topic[]
}

export const SubjectAccordion: React.FC<SubjectProps> = ({ name, progress, topics }) => {
  const [isOpen, setIsOpen] = useState(false)

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'mastered': return <CheckCircle2 className="w-4 h-4 text-accent-green" />
      case 'critical': return <AlertTriangle className="w-4 h-4 text-accent-red" />
      case 'studying': return <Circle className="w-4 h-4 text-primary fill-primary/20" />
      default: return <Circle className="w-4 h-4 text-white/20" />
    }
  }

  return (
    <div className={cn(
      "premium-card transition-all duration-300",
      isOpen ? "border-primary/30 bg-primary/5" : "hover:border-white/20"
    )}>
      <button 
        onClick={() => setIsOpen(!isOpen)}
        className="w-full p-5 flex items-center justify-between"
      >
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-white/5 flex items-center justify-center font-bold text-white/80">
            {name.charAt(0)}
          </div>
          <div className="text-left">
            <h4 className="font-bold text-lg">{name}</h4>
            <div className="flex items-center gap-3 mt-1">
              <div className="w-32 h-1 bg-white/5 rounded-full overflow-hidden">
                <motion.div 
                  initial={{ width: 0 }}
                  animate={{ width: `${progress}%` }}
                  className="h-full bg-primary"
                />
              </div>
              <span className="text-xs font-bold text-white/40">{progress}%</span>
            </div>
          </div>
        </div>
        <ChevronDown className={cn("w-5 h-5 text-white/40 transition-transform", isOpen && "rotate-180")} />
      </button>

      <AnimatePresence initial={false}>
        {isOpen && (
          <motion.div
            key="content"
            initial="collapsed"
            animate="open"
            exit="collapsed"
            variants={{
              open: { opacity: 1, height: "auto", transition: { duration: 0.3, ease: [0.04, 0.62, 0.23, 0.98] } },
              collapsed: { opacity: 0, height: 0, transition: { duration: 0.2, ease: [0.04, 0.62, 0.23, 0.98] } }
            }}
            className="overflow-hidden border-t border-white/5"
          >
            <div className="p-5 space-y-3 bg-black/20">
              {topics.map((topic) => (
                <div key={topic.id} className="flex items-center justify-between p-3 rounded-lg bg-white/[0.02] border border-white/5 hover:bg-white/[0.05] transition-colors">
                  <div className="flex items-center gap-3">
                    {getStatusIcon(topic.status)}
                    <span className="text-sm font-medium text-white/80">{topic.name}</span>
                  </div>
                  <div className="flex items-center gap-4">
                    <span className="text-[10px] font-bold text-white/40 uppercase tracking-widest">{topic.progress}% Domínio</span>
                    <div className="w-16 h-1 bg-white/5 rounded-full overflow-hidden">
                      <div 
                        className="h-full bg-white/20" 
                        style={{ width: `${topic.progress}%` }} 
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
