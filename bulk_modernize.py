#!/usr/bin/env python3
"""
Bulk modernize all remaining HTML files with green theme.
Replaces old blue color variables and hex colors with new green variables.
"""

import os
import re
from pathlib import Path

TEMPLATES_DIR = "/home/kipruto/Desktop/vote/university_evoting/templates/accounts"

def replace_colors_in_content(content):
    """Replace old blue colors with green theme throughout content."""
    
    # CSS variable replacements (most important first)
    replacements = [
        # Variable name replacements
        ('var(--primary-blue)', 'var(--primary)'),
        ('var(--secondary-blue)', 'var(--accent)'),
        ('var(--accent-gold)', 'var(--warning-yellow)'),
        ('var(--light-gray)', 'var(--light-bg)'),
        ('var(--dark-gray)', 'var(--text-secondary)'),
        
        # Direct color replacements in gradients
        ('linear-gradient(135deg, var(--secondary-blue) 0%, var(--primary-blue) 100%)', 'var(--accent)'),
        ('linear-gradient(135deg, var(--secondary-blue)', 'linear-gradient(135deg, var(--accent)'),
        
        # Hex colors to variables
        ('rgba(52, 152, 219, 0.1)', 'rgba(16, 185, 129, 0.05)'),
        ('rgba(52, 152, 219, 0.15)', 'rgba(16, 185, 129, 0.1)'),
        ('rgba(52, 152, 219, 0.25)', 'rgba(16, 185, 129, 0.2)'),
        ('rgba(52, 152, 219, 0.3)', 'rgba(16, 185, 129, 0.3)'),
        ('rgba(41, 128, 185, 0.05)', 'rgba(16, 185, 129, 0.05)'),
        
        # Direct hex replacements
        ('#2c3e50', 'var(--primary)'),
        ('#3498db', 'var(--accent)'),
        ('#34a853', 'var(--accent)'),
        ('#27ae60', 'var(--accent)'),
        ('#229954', 'var(--accent)'),
        ('#f39c12', 'var(--warning-yellow)'),
        ('#f59e0b', 'var(--warning-yellow)'),
        ('#d68910', 'var(--warning-yellow)'),
        ('#e74c3c', 'var(--error-red)'),
        ('#ef4444', 'var(--error-red)'),
        
        # Background hex colors
        ('#e3f2fd', 'rgba(16, 185, 129, 0.05)'),
        ('#f3e5f5', 'rgba(16, 185, 129, 0.05)'),
        ('#f0f7ff', 'rgba(16, 185, 129, 0.05)'),
        ('#e8f5e9', 'rgba(16, 185, 129, 0.05)'),
        ('#fff3cd', 'rgba(245, 158, 11, 0.05)'),
        ('#fff8e1', 'rgba(245, 158, 11, 0.05)'),
        ('#fff9c4', 'rgba(245, 158, 11, 0.05)'),
        ('#ffebee', 'rgba(239, 68, 68, 0.05)'),
        ('#c8e6c9', 'rgba(16, 185, 129, 0.15)'),
        ('#bbdefb', 'rgba(16, 185, 129, 0.1)'),
        ('#ecf0f1', 'var(--light-bg)'),
        ('#f5f7fa', 'var(--light-bg)'),
        ('#f8f9fa', 'var(--light-bg)'),
        ('#f5f8fa', 'var(--light-bg)'),
        ('#f9fafb', 'var(--light-bg)'),
        
        # White references
        ('background: white', 'background: var(--white)'),
        ('background-color: white', 'background-color: var(--white)'),
        ('background: white;', 'background: var(--white);'),
        
        # Box shadows - reduce intensity
        ('box-shadow: 0 12px 45px rgba(0,0,0,0.1)', 'box-shadow: 0 4px 12px rgba(0,0,0,0.08)'),
        ('box-shadow: 0 10px 40px rgba(0,0,0,0.12)', 'box-shadow: 0 4px 12px rgba(0,0,0,0.08)'),
        ('box-shadow: 0 8px 20px rgba(52, 152, 219, 0.25)', 'box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2)'),
        ('box-shadow: 0 8px 20px rgba(52, 152, 219, 0.15)', 'box-shadow: 0 4px 12px rgba(16, 185, 129, 0.1)'),
        ('box-shadow: 0 5px 20px rgba(52, 152, 219, 0.15)', 'box-shadow: 0 4px 12px rgba(16, 185, 129, 0.1)'),
        
        # Border radius standardization
        ('border-radius: 15px', 'border-radius: 12px'),
        ('border-radius: 10px', 'border-radius: 12px'),
        
        # Background gradients
        ('background: linear-gradient(135deg, #f5f7fa 0%, #e4edf5 100%)', 'background: var(--light-bg)'),
        ('background-image: linear-gradient(135deg, #f5f7fa 0%, #e4edf5 100%)', 'background: var(--light-bg)'),
        ('background-image: linear-gradient(135deg, rgba(52, 152, 219, 0.1)', 'background: rgba(16, 185, 129, 0.05)'),
    ]
    
    for old, new in replacements:
        content = content.replace(old, new)
    
    return content

def modernize_file(file_path):
    """Modernize a single HTML file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Apply color replacements
        content = replace_colors_in_content(content)
        
        # Fix :root variables if they use old color scheme
        root_pattern = r':root\s*\{[^}]*--primary-blue[^}]*\}'
        if re.search(root_pattern, content):
            new_root = """:root {
        --primary: #0f172a;
        --accent: #10b981;
        --light-bg: #f8fafc;
        --border: #e2e8f0;
        --text-primary: #1e293b;
        --text-secondary: #64748b;
        --white: #ffffff;
        --success-green: #10b981;
        --error-red: #ef4444;
        --warning-yellow: #f59e0b;
    }"""
            content = re.sub(root_pattern, new_root, content, flags=re.DOTALL)
        
        # Only write if changes were made
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"✗ Error {file_path}: {str(e)[:50]}")
        return False

def main():
    """Main function to modernize all remaining HTML files."""
    if not os.path.exists(TEMPLATES_DIR):
        print(f"❌ Templates directory not found: {TEMPLATES_DIR}")
        return
    
    # Get all HTML files
    html_files = sorted([f for f in os.listdir(TEMPLATES_DIR) if f.endswith('.html')])
    
    # Skip these files
    skip_files = {'base.html', 'univote_base_modern.html', 'admin_notification.html'}
    
    # Files we've already modernized
    modernized_already = {
        'accessible_voting.html',
        'account_security.html', 
        'account_suspended.html',
        'access_denied.html',
        'admin_analytics.html',
        'admin_audit_logs.html',
        'candidate_details.html',
        'candidate_list.html',
        'election_list.html',
        'login.html',
    }
    
    html_files = [f for f in html_files if f not in skip_files and f not in modernized_already]
    
    print(f"📝 Modernizing {len(html_files)} files...\n")
    
    modernized = 0
    skipped = 0
    
    for html_file in html_files:
        file_path = os.path.join(TEMPLATES_DIR, html_file)
        if modernize_file(file_path):
            print(f"✓ {html_file}")
            modernized += 1
        else:
            skipped += 1
    
    print(f"\n✅ Complete!")
    print(f"   Modernized: {modernized} files")
    print(f"   Skipped: {skipped} files (already modern)")
    print(f"   Total: {len(html_files)} files processed")

if __name__ == '__main__':
    main()
