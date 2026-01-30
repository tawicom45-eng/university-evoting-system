#!/usr/bin/env python3
"""
Batch modernize all remaining HTML pages - Fixed version
"""
import os
import re
from pathlib import Path

SKIP_FILES = {
    'base.html', 'univote_base.html', 'univote_base_modern.html',
    'header.html', 'footer.html', 'sidebar.html', 'breadcrumbs.html', 
    'messages.html', 'pagination.html', 'modal_base.html',
    'confirmation_modal.html', 'loading_spinner.html', 'language_selector.html',
    'email.html', 'footer_backup.html', 'confirmation_email.html'
}

def is_already_modern(content):
    """Check if already modernized"""
    return '--accent:' in content or 'var(--accent)' in content

def get_title_from_file(content):
    """Extract title from Django template block"""
    match = re.search(r'{%\s*block\s+title\s*%}([^%]+)', content)
    if match:
        title = match.group(1).strip()
        title = title.replace(' - University eVoting System', '').strip()
        return title
    return "Page"

def modernize_file(filepath):
    """Modernize a single HTML file with proper structure"""
    filename = os.path.basename(filepath)
    
    # Skip special files
    if filename in SKIP_FILES:
        return False, "Template file"
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Skip if already modern
        if is_already_modern(content):
            return False, "Already modern"
        
        # Extract title
        title = get_title_from_file(content)
        
        # Create modern CSS block
        modern_css = '''{% block extra_css %}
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
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 20px;
        margin: 40px 0;
    }
    
    .stat-card {
        background: var(--white);
        padding: 28px;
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
        font-size: 32px;
        font-weight: 700;
        color: var(--accent);
        margin-bottom: 8px;
    }
    
    .stat-label {
        font-size: 13px;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 500;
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
        flex-wrap: wrap;
    }
    
    .btn {
        padding: 10px 18px;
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
            gap: 15px;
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
        
        # Create modern hero block
        stat_template = "{{ stat_|default:\"—\" }}"
        modern_hero = f'''{% raw %}{{% endraw %}}block hero %}}
<div class="page-container">
    <div class="content-wrapper">
        <div class="page-header">
            <h1>{title}</h1>
            <p>Information and tools for {title}</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">{{{{ stat_1|default:"—" }}}}</div>
                <div class="stat-label">Status</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{{{ stat_2|default:"—" }}}}</div>
                <div class="stat-label">Activity</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{{{ stat_3|default:"—" }}}}</div>
                <div class="stat-label">Updated</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{{{ stat_4|default:"—" }}}}</div>
                <div class="stat-label">Events</div>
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
                <p class="card-content">Access important features and functionality.</p>
                <div class="card-actions">
                    <a href="#" class="btn btn-primary">Explore</a>
                    <a href="#" class="btn btn-secondary">Details</a>
                </div>
            </div>
            <div class="content-card">
                <h3 class="card-title">Support</h3>
                <p class="card-content">Need help? Contact support for assistance.</p>
                <div class="card-actions">
                    <a href="#" class="btn btn-primary">Contact</a>
                    <a href="#" class="btn btn-secondary">Help</a>
                </div>
            </div>
        </div>
    </div>
</div>
{{% raw %}}{% endraw %}}endblock %}}
'''
        
        # Find the extends line
        extends_match = re.search(r'{%\s*extends\s+[\'"][^\'"]+[\'"\s]*%}', content)
        if not extends_match:
            return False, "No extends block"
        
        # Find title block end
        title_match = re.search(r'{%\s*block\s+title\s*%}[^%]+{%\s*endblock\s*%}', content)
        
        # Remove all extra_css blocks
        content = re.sub(r'{%\s*block\s+extra_css\s*%}.*?{%\s*endblock\s*%}\n*', '', content, flags=re.DOTALL)
        
        # Remove all hero blocks
        content = re.sub(r'{%\s*block\s+hero\s*%}.*?{%\s*endblock\s*%}\n*', '', content, flags=re.DOTALL)
        
        # Insert modern CSS and hero after title block
        if title_match:
            insert_pos = title_match.end()
            content = content[:insert_pos] + '\n\n' + modern_css + '\n' + modern_hero + '\n' + content[insert_pos:]
        else:
            # Fallback: insert after extends
            insert_pos = extends_match.end()
            content = content[:insert_pos] + '\n\n' + modern_css + '\n' + modern_hero + '\n' + content[insert_pos:]
        
        # Ensure content and pagination blocks exist
        if '{% block content %}' not in content:
            content += '\n{% block content %}{% endblock %}'
        if '{% block pagination %}' not in content:
            content += '\n{% block pagination %}{% endblock %}'
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return True, "Modernized"
    except Exception as e:
        return False, f"Error: {str(e)}"

# Main execution
if __name__ == '__main__':
    accounts_dir = Path('/home/kipruto/Desktop/vote/university_evoting/templates/accounts')
    
    modernized = 0
    skipped = 0
    
    for html_file in sorted(accounts_dir.glob('*.html')):
        success, msg = modernize_file(str(html_file))
        if success:
            modernized += 1
            print(f"✓ {html_file.name}")
        elif msg == "Already modern":
            skipped += 1
    
    print(f"\n✅ Modernized: {modernized} files")
