import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

// Removed React.StrictMode to prevent Cesium double-mounting crashes
ReactDOM.createRoot(document.getElementById('root')).render(
    <App />
)
