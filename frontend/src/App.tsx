import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Routes, Route } from 'react-router-dom'

import { Layout } from './components/Layout'

import { Dashboard } from './pages/Dashboard'
import EditalPage from './pages/EditalPage'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
})

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Layout>
        <Routes>

          <Route
            path="/"
            element={<Dashboard />}
          />

          <Route
            path="/edital"
            element={<EditalPage />}
          />

        </Routes>
      </Layout>
    </QueryClientProvider>
  )
}

export default App