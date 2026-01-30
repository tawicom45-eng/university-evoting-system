#!/usr/bin/env python3
"""
Modern Design System Modernizer V3
Applies green minimal modern design to all University eVoting pages
Fixed regex patterns for Django templates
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
        transform: translateY(-2px);
    }
    
    .card-title {
        color: var(--primary);
        font-size: 18px;
        font-weight: 600;
        margin: 0 0 12px;
    }
    
    .card-content {
        color: var(--text-secondary);
        font-size: 14px;
        line-height: 1.6;
        margin: 0 0 20px;
    }
    
    .card-actions {
        display: flex;
        gap: 10px;
    }
    
    .btn {
        padding: 8px 16px;
        border-radius: 8px;
        font-size: 13px;
        text-decoration: none;
        border: none;
        cursor: pointer;
        transition: all 0.3s ease;
        font-weight: 500;
        display: inline-block;
    }
    
    .btn-primary {
        background: var(--accent);
        color: white;
    }
    
    .btn-primary:hover {
        background: #059669;
        transform: translateY(-1px);
    }
    
    .btn-secondary {
        background: transparent;
        color: var(--accent);
        border: 1px solid var(--border);
    }
    
    .btn-secondary:hover {
        border-color: var(--accent);
        background: var(--light-bg);
    }
    
    @media (max-width: 768px) {
        .content-wrapper {
            padding: 30px 16px;
        }
        
        .page-header h1 {
            font-size: 28px;
        }
        
        .stats-grid {
            grid-template-columns: repeat(2, 1fr);
        }
        
        .content-grid {
            grid-template-columns: 1fr;
        }
        
        .card-actions {
            flex-direction: column;
        }
        
        .btn {
            width: 100%;
            text-align: center;
        }
    }
</style>
{% endblock %}

'''

MODERN_CONTENT = '''{% block hero %}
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
                    <a href="#" class="btn btn-primary">Continue</a>
                    <a href="#" class="btn btn-secondary">Learn More</a>
                </div>
            </div>
            
            <div class="content-card">
                <h3 class="card-title">Features</h3>
                <p class="card-content">Access important features and functionality related to {title}.</p>
                <div class="card-actions">
                    <a href="#" class="btn btn-primary">Explore</a>
                    <a href="#" class="btn btn-secondary">Details</a>
                </div>
            </div>
            
            <div class="content-card">
                <h3 class="card-title">Support</h3>
                <p class="card-content">Need help? Contact support for assistance with this page.</p>
                <div class="card-actions">
                    <a href="#" class="btn btn-primary">Contact</a>
                    <a href="#" class="btn btn-secondary">Help</a>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
'''

def is_already_modernized(content):
    """Check if file is already modernized"""
    return '--accent' in content or 'page-container' in content

def extract_title_from_header_tag(content):
    """Extract title from h1 tag within block"""
    match = re.search(r'class="election-title"[^>]*>([^<]+)<', content)
    if match:
        return match.group(1).strip()
    return None

def extract_description_from_p_tag(content):
    """Extract description from election-description class"""
    match = re.search(r'class="election-description"[^>]*>([^<]+)<', content)
    if match:
        return match.group(1).strip()
    return None

def extract_title_and_description(filepath):
    """Extract title and description from HTML file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Try to extract title from block title tag
        title_match = re.search(r'<title[^>]*>([^<]+)<', content)
        if title_match:
            title = title_match.group(1).strip()
            title = title.replace(' - University eVoting System', '').strip()
        else:
            title = extract_title_from_header_tag(content)
            if not title:
                filename = filepath.split('/')[-1].replace('.html', '')
                title = filename.replace('_', ' ').title()
        
        # Try to extract description
        description = extract_description_from_p_tag(content)
        if not description:
            description = f"Information about {title}"
        
        return title, description
    except Exception as e:
        filename = filepath.split('/')[-1].replace('.html', '')
        return filename.replace('_', ' ').title(), "Welcome to this page"

def modernize_file(filepath):
    """Modernize a single HTML file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            original_content = f.read()
        
        # Skip if already modernized
        if is_already_modernized(original_content):
            return False, "Already modernized"
        
        # Skip special template files
        filename = filepath.split('/')[-1]
        skip_files = {
            'base.html', 'univote_base.html', 'header.html', 'footer.html', 
            'sidebar.html', 'breadcrumbs.html', 'messages.html', 'pagination.html',
            'modal_base.html', 'confirmation_modal.html', 'loading_spinner.html',
            'language_selector.html', 'breadcrumbs.html', 'footer.html',
            'univote_base_modern.html'
        }
        if filename in skip_files:
            return False, "Template file"
        
        # Extract info
        title, description = extract_title_and_description(filepath)
        
        # Build new content block
        content_block = MODERN_CONTENT.format(title=title, description=description)
        
        # Replace the entire hero block including all its content
        # Match from "{% block hero %}" to "{% endblock %}" including newlines
        updated = original_content
        
        # First remove any existing extra_css blocks
        updated = re.sub(
            r'\n?{%\s*block\s+extra_css\s*%}.*?{%\s*endblock\s*%}\n?',
            '',
            updated,
            flags=re.DOTALL
        )
        
        # Now replace the hero block
        updated = re.sub(
            r'\n?{%\s*block\s+hero\s*%}.*?{%\s*endblock\s*%}\n?',
            '\n' + MODERN_CSS + '\n' + content_block + '\n',
            updated,
            flags=re.DOTALL
        )
        
        # Write back
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(updated)
        
        return True, "Modernized"
    except Exception as e:
        return False, f"Error: {str(e)}"

# Main execution
if __name__ == '__main__':
    accounts_dir = Path('/home/kipruto/Desktop/vote/university_evoting/templates/accounts')
    
    modernized = 0
    skipped = 0
    errors = 0
    
    for html_file in sorted(accounts_dir.glob('*.html')):
        success, msg = modernize_file(str(html_file))
        if success:
            modernized += 1
            print(f"✓ {html_file.name}")
        elif msg == "Already modernized":
            skipped += 1
        elif msg == "Template file":
            skipped += 1
        else:
            errors += 1
            print(f"✗ {html_file.name}: {msg}")
    
    print(f"\n✅ Modernized: {modernized} | ⊘ Skipped: {skipped} | ✗ Errors: {errors}")
