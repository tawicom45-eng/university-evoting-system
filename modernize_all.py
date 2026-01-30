#!/usr/bin/env python3
"""
Modern Design System Modernizer
Applies green minimal modern design to all University eVoting pages
"""

import os
import re
from pathlib import Path

MODERN_CSS = '''{% block extra_css %}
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
{% endblock %}'''

MODERN_CONTENT = '''{% block hero %}{% endblock %}

{% block content %}
<div class="page-container">
    <div class="content-wrapper">
        <div class="page-header">
            <h1>{title}</h1>
            <p>{description}</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">{{ stat_1_value|default:"—" }}</div>
                <div class="stat-label">{{ stat_1_label|default:"Status" }}</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ stat_2_value|default:"—" }}</div>
                <div class="stat-label">{{ stat_2_label|default:"Activity" }}</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ stat_3_value|default:"—" }}</div>
                <div class="stat-label">{{ stat_3_label|default:"Updated" }}</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ stat_4_value|default:"—" }}</div>
                <div class="stat-label">{{ stat_4_label|default:"Events" }}</div>
            </div>
        </div>
        
        <div class="content-grid">
            <div class="content-card">
                <h3 class="card-title">Overview</h3>
                <p class="card-content">This page displays key information and tools for {title}.</p>
                <div class="card-actions">
                    <a href="{% url 'voting_home' %}" class="btn btn-primary">Continue</a>
                    <a href="{% url 'voting_guidelines' %}" class="btn btn-secondary">Guidelines</a>
                </div>
            </div>
            
            <div class="content-card">
                <h3 class="card-title">Details</h3>
                <p class="card-content">Connect to backend data when ready. Replace placeholders with live content from the system.</p>
                <div class="card-actions">
                    <a href="{% url 'election_list' %}" class="btn btn-primary">Elections</a>
                    <a href="{% url 'voting_home' %}" class="btn btn-secondary">Dashboard</a>
                </div>
            </div>
            
            <div class="content-card">
                <h3 class="card-title">Support</h3>
                <p class="card-content">Need help? Contact the support team for assistance with this page.</p>
                <div class="card-actions">
                    <a href="{% url 'contact_us' %}" class="btn btn-primary">Contact</a>
                    <a href="{% url 'voting_guidelines' %}" class="btn btn-secondary">Learn More</a>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}

{% block pagination %}{% endblock %}'''

def extract_title_and_description(filepath):
    """Extract title and description from HTML file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Try to extract title from block title
        title_match = re.search(r'{% block title %}([^-]*)', content)
        title = title_match.group(1).strip() if title_match else "Page"
        
        # Clean title
        title = title.replace(' - University eVoting System', '').replace('System', '').strip()
        
        # Try to extract description from election-description
        desc_match = re.search(r'class="election-description">([^<]*)', content)
        description = desc_match.group(1).strip() if desc_match else f"Information about {title}"
        
        return title, description
    except:
        return "Page", "Information and tools for this page"

def modernize_file(filepath):
    """Modernize a single HTML file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Skip if already modernized
        if 'var(--accent)' in content or '_modern' in filepath or '_standalone' in filepath:
            return False
        
        # Extract info
        title, description = extract_title_and_description(filepath)
        
        # Replace old block hero with new extra_css and content
        new_content = MODERN_CSS + '\n' + MODERN_CONTENT.format(
            title=title,
            description=description
        )
        
        # Remove old hero block
        content = re.sub(r'{% block hero %}.*?{% endblock %}', '', content, flags=re.DOTALL)
        
        # Remove old content block
        content = re.sub(r'{% block content %}.*?{% endblock %}', '', content, flags=re.DOTALL)
        
        # Remove old pagination block
        content = re.sub(r'{% block pagination %}.*?{% endblock %}', '', content, flags=re.DOTALL)
        
        # Insert new CSS and content before endblock
        insert_pos = content.rfind('{% endblock %}')
        if insert_pos != -1:
            content = content[:insert_pos] + new_content + '\n' + content[insert_pos:]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return True
    except Exception as e:
        print(f"Error processing {filepath}: {e}")
        return False

# Main execution
if __name__ == '__main__':
    accounts_dir = Path('/home/kipruto/Desktop/vote/university_evoting/templates/accounts')
    
    modernized = 0
    for html_file in sorted(accounts_dir.glob('*.html')):
        if '_modern' not in html_file.name and '_standalone' not in html_file.name:
            if modernize_file(str(html_file)):
                modernized += 1
                print(f"✓ Modernized: {html_file.name}")
    
    print(f"\n✅ Total files modernized: {modernized}")
