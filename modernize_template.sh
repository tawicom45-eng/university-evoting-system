#!/bin/bash

# Color Variables
PRIMARY="#0f172a"
ACCENT="#10b981"
LIGHT_BG="#f8fafc"
BORDER="#e2e8f0"
TEXT_PRIMARY="#1e293b"
TEXT_SECONDARY="#64748b"
WHITE="#ffffff"

# Template CSS for all pages
MODERN_CSS='{% block extra_css %}
<style>
    :root {
        --primary: #0f172a;
        --accent: #10b981;
        --light-bg: #f8fafc;
        --border: #e2e8f0;
        --text-primary: #1e293b;
        --text-secondary: #64748b;
        --white: #ffffff;
    }
    
    .page-container {
        background: var(--light-bg);
        min-height: 100vh;
    }
    
    .content-wrapper {
        max-width: 1000px;
        margin: 0 auto;
        padding: 50px 20px;
    }
    
    .page-header {
        text-align: center;
        margin-bottom: 60px;
    }
    
    .page-header h1 {
        color: var(--primary);
        font-size: 36px;
        font-weight: 700;
        margin: 0 0 12px;
        letter-spacing: -0.5px;
    }
    
    .page-header p {
        color: var(--text-secondary);
        font-size: 16px;
        margin: 0;
        line-height: 1.6;
    }
    
    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 20px;
        margin: 40px 0;
    }
    
    .stat-card {
        background: var(--white);
        padding: 25px;
        border-radius: 12px;
        border: 1px solid var(--border);
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .stat-card:hover {
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
        transform: translateY(-2px);
    }
    
    .stat-value {
        font-size: 28px;
        font-weight: 700;
        color: var(--accent);
        margin-bottom: 8px;
    }
    
    .stat-label {
        font-size: 13px;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .content-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
        gap: 25px;
        margin-top: 40px;
    }
    
    .content-card {
        background: var(--white);
        border-radius: 12px;
        padding: 30px;
        border: 1px solid var(--border);
        transition: all 0.3s ease;
    }
    
    .content-card:hover {
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
    }
    
    .card-title {
        color: var(--primary);
        font-size: 18px;
        font-weight: 700;
        margin: 0 0 15px;
    }
    
    .card-content {
        color: var(--text-secondary);
        font-size: 14px;
        line-height: 1.6;
        margin-bottom: 20px;
    }
    
    .card-actions {
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
    }
    
    .btn {
        padding: 9px 18px;
        border-radius: 8px;
        text-decoration: none;
        font-weight: 600;
        transition: all 0.2s ease;
        border: none;
        cursor: pointer;
        font-size: 13px;
        display: inline-flex;
        align-items: center;
        gap: 6px;
    }
    
    .btn-primary {
        background: var(--accent);
        color: white;
    }
    
    .btn-primary:hover {
        background: #059669;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
    }
    
    .btn-secondary {
        background: transparent;
        color: var(--accent);
        border: 1.5px solid var(--accent);
    }
    
    .btn-secondary:hover {
        background: #f0fdf4;
        transform: translateY(-1px);
    }
    
    @media (max-width: 768px) {
        .content-wrapper {
            padding: 30px 16px;
        }
        
        .page-header h1 {
            font-size: 24px;
        }
        
        .stats-grid {
            grid-template-columns: repeat(2, 1fr);
        }
        
        .content-grid {
            grid-template-columns: 1fr;
        }
    }
</style>
{% endblock %}'

echo "Modern CSS Template Ready for All Pages"
echo "Apply to pages by replacing old CSS with modern CSS above"
