import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'
import { applyTheme, readTheme } from './theme'

void readTheme().then(theme => {
  applyTheme(theme)
  createRoot(document.getElementById('root')!).render(
    <StrictMode>
      <App initialTheme={theme} />
    </StrictMode>,
  )
})
