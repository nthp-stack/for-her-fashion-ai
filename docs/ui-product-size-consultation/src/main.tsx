import { createRoot } from 'react-dom/client'
import { ConsultationPanel } from './ConsultationPanel'
import '@chatbot/components/blocks.css'
import './styles.css'

createRoot(document.getElementById('root')!).render(<ConsultationPanel />)
