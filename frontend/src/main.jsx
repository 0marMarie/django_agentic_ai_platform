import React from 'react'
import ReactDOM from 'react-dom/client'
import { ConfigProvider } from 'antd'
import App from './App.jsx'
import './index.css'

// Ant Design theme configuration - Modern purple/indigo theme
const theme = {
  token: {
    colorPrimary: '#7c3aed',
    colorSuccess: '#10b981',
    colorWarning: '#f59e0b',
    colorError: '#ef4444',
    colorInfo: '#3b82f6',
    borderRadius: 12,
    fontSize: 14,
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
    colorBgContainer: '#ffffff',
    colorBorder: '#e2e8f0',
    colorTextBase: '#1e293b',
    colorTextSecondary: '#64748b',
  },
  components: {
    Button: {
      primaryShadow: '0 4px 12px rgba(124, 58, 237, 0.25)',
      borderRadius: 10,
    },
    Card: {
      borderRadius: 12,
      boxShadow: '0 1px 3px rgba(124, 58, 237, 0.08), 0 1px 2px rgba(0, 0, 0, 0.06)',
    },
    Input: {
      borderRadius: 10,
    },
  },
}

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <ConfigProvider theme={theme}>
      <App />
    </ConfigProvider>
  </React.StrictMode>,
)

