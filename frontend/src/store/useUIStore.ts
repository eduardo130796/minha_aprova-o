import { create } from 'zustand'

interface UIState {
  sidebarOpen: boolean
  toggleSidebar: () => void
  activeSubject: number | null
  setActiveSubject: (id: number | null) => void
  activeTab: string
  setActiveTab: (tab: string) => void
  expandedSubjectId: number | null
  setExpandedSubjectId: (id: number | null) => void
  highlightedTopicId: number | null
  setHighlightedTopicId: (id: number | null) => void
}

export const useUIStore = create<UIState>((set) => ({
  sidebarOpen: true,
  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
  activeSubject: null,
  setActiveSubject: (id) => set({ activeSubject: id }),
  activeTab: 'Dashboard',
  setActiveTab: (tab) => set({ activeTab: tab }),
  expandedSubjectId: null,
  setExpandedSubjectId: (id) => set({ expandedSubjectId: id }),
  highlightedTopicId: null,
  setHighlightedTopicId: (id) => set({ highlightedTopicId: id }),
}))
