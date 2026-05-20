import React from 'react'
import { useUIStore } from '../store/useUIStore'
import { LayoutDashboard, BookOpen, Calendar, Trophy, Settings, Menu, X, Rocket } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { cn } from '../utils/cn'
import { Link, useLocation } from 'react-router-dom'

export const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const location = useLocation()
  const { sidebarOpen, toggleSidebar } = useUIStore()

  const menuItems = [
    {
      icon: LayoutDashboard,
      label: 'Dashboard',
      path: '/',
    },
    {
      icon: BookOpen,
      label: 'Edital',
      path: '/edital',
    },
    {
      icon: Calendar,
      label: 'Revisões',
      path: '/reviews',
    },
    {
      icon: Trophy,
      label: 'Conquistas',
      path: '/achievements',
    },
    {
      icon: Settings,
      label: 'Configurações',
      path: '/settings',
    },
  ]

  return (
    <div className="min-h-screen bg-background flex text-white">
      {/* Sidebar */}
      <AnimatePresence mode="wait">
        {sidebarOpen && (
          <motion.aside
            initial={{ width: 0, opacity: 0 }}
            animate={{ width: 280, opacity: 1 }}
            exit={{ width: 0, opacity: 0 }}
            className="border-r border-white/10 bg-white/[0.02] backdrop-blur-xl flex flex-col z-50 overflow-hidden"
          >
            <div className="p-8 flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary to-secondary flex items-center justify-center shadow-lg shadow-primary/20">
                <Rocket className="w-6 h-6 text-white" />
              </div>
              <span className="text-xl font-bold tracking-tight glow-text">Minha Aprovação</span>
            </div>

            <nav className="flex-1 px-4 py-4 space-y-2">
              {menuItems.map((item) => (
                <Link
                  to={item.path}
                  key={item.label}
                  className={cn(
                    "w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 group",
                    location.pathname === item.path
                      ? "bg-primary/10 text-primary-light border border-primary/20 shadow-[0_0_20px_rgba(139,92,246,0.1)]"
                      : "text-white/60 hover:bg-white/5 hover:text-white"
                  )}
                >
                  <item.icon
                    className={cn(
                      "w-5 h-5",
                      location.pathname === item.path
                        ? "text-primary"
                        : "text-white/40 group-hover:text-white/80"
                    )}
                  />

                  <span className="font-medium">
                    {item.label}
                  </span>
                </Link>
              ))}
            </nav>

            <div className="p-6">
              <div className="premium-card p-4 space-y-3 bg-gradient-to-br from-primary/5 to-secondary/5">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-white/60">Streak Atual</span>
                  <span className="text-secondary font-bold">🔥 12 dias</span>
                </div>
                <div className="h-1.5 w-full bg-white/5 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: '80%' }}
                    className="h-full bg-gradient-to-r from-primary to-secondary"
                  />
                </div>
              </div>
            </div>
          </motion.aside>
        )}
      </AnimatePresence>

      {/* Main Content */}
      <main className="flex-1 flex flex-col relative h-screen overflow-hidden">
        {/* Topbar */}
        <header className="h-20 border-b border-white/10 flex items-center justify-between px-8 bg-background/50 backdrop-blur-md z-40">
          <div className="flex items-center gap-4">
            <button
              onClick={toggleSidebar}
              className="p-2 rounded-lg hover:bg-white/5 transition-colors"
            >
              {sidebarOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
            <div>
              <h1 className="text-lg font-semibold">Olá, Futuro Aprovado! 👋</h1>
              <p className="text-sm text-white/40 italic">"O sucesso é a soma de pequenos esforços repetidos dia após dia."</p>
            </div>
          </div>

          <div className="flex items-center gap-6">
            <div className="flex flex-col items-end">
              <span className="text-xs text-white/40 uppercase tracking-widest font-bold">Progresso Total</span>
              <span className="text-lg font-mono font-bold text-secondary">42.5%</span>
            </div>
            <div className="w-12 h-12 rounded-full border-2 border-primary/20 p-1">
              <div className="w-full h-full rounded-full bg-primary/10 flex items-center justify-center font-bold">
                MA
              </div>
            </div>
          </div>
        </header>

        {/* Scrollable Area */}
        <div className="flex-1 overflow-y-auto overflow-x-hidden p-8">
          {children}
        </div>
      </main>
    </div>
  )
}
