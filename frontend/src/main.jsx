import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'
import { Toaster } from 'react-hot-toast'

ReactDOM.createRoot(document.getElementById('root')).render(
    <React.StrictMode>
        <Toaster
            position="top-right"
            toastOptions={{
                duration: 4000,
                style: {
                    background: '#1e1e2e',
                    color: '#cdd6f4',
                    border: '1px solid rgba(243, 139, 168, 0.3)',
                    borderRadius: '12px',
                    fontSize: '14px',
                },
            }}
        />
        <App />
    </React.StrictMode>,
)
