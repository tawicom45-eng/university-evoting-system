#!/usr/bin/env python3
"""
Modernize all HTML templates with green theme while retaining all content.
Replaces old blue color variables with new green color variables.
"""

import os
import re

TEMPLATES_DIR = "/home/kipruto/Desktop/vote/university_evoting/templates/accounts"

# Color mappings - old blue variables to new green variables
COLOR_REPLACEMENTS = [
    # CSS Variable replacements
    ("--primary-blue", "--primary"),
    ("--secondary-blue", "--accent"),
    ("--accent-gold", "--warning-yellow"),
    ("--light-gray", "--light-bg"),
    ("--dark-gray", "--text-secondary"),
    ("var(--success-green): #27ae60", "var(--success-green): #10b981"),
    ("var(--error-red): #e74c3c", "var(--error-red): #ef4444"),
    
    # Hex color replacements
    ("#2c3e50", "var(--primary)"),
    ("#3498db", "var(--accent)"),
    ("#34a853", "var(--accent)"),
    ("#f39c12", "var(--warning-yellow)"),
    ("#f59e0b", "var(--warning-yellow)"),
    ("linear-gradient(135deg, var(--secondary-blue) 0%, var(--primary-blue) 100%)", "var(--accent)"),
    ("linear-gradient(135deg, var(--secondary-blue)", "linear-gradient(135deg, var(--accent)"),
    
    # Gradient replacements
    ("#e3f2fd", "rgba(16, 185, 129, 0.05)"),
    ("#f3e5f5", "rgba(16, 185, 129, 0.05)"),
    ("#f0f7ff", "rgba(16, 185, 129, 0.05)"),
    ("#e8f5e9", "rgba(16, 185, 129, 0.05)"),
    ("#fff3cd", "rgba(245, 158, 11, 0.05)"),
    ("#fff8e1", "rgba(245, 158, 11, 0.05)"),
    ("#ffebee", "rgba(239, 68, 68, 0.05)"),
    ("#ecf0f1", "var(--light-bg)"),
    
    # Box shadows - reduce intensity
    ("box-shadow: 0 12px 45px rgba(0,0,0,0.1)", "box-shadow: 0 4px 12px rgba(0,0,0,0.08)"),
    ("box-shadow: 0 10px 40px rgba(0,0,0,0.12)", "box-shadow: 0 4px 12px rgba(0,0,0,0.08)"),
    ("box-shadow: 0 8px 20px rgba(52, 152, 219, 0.25)", "box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2)"),
    
    # Border radius standardization
    ("border-radius: 15px", "border-radius: 12px"),
    ("border-radius: 10px", "border-radius: 12px"),
    
    # Background gradients
    ("background: linear-gradient(135deg, #f5f7fa 0%, #e4edf5 100%)", "background: var(--light-bg)"),
    ("background-color: #f8f9fa", "background-color: var(--light-bg)"),
]

def modernize_file(file_path):
    """Modernize a single HTML file with green theme."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Apply all replacements
        for old, new in COLOR_REPLACEMENTS:
            # Use case-insensitive replacement where appropriate
            if "linear-gradient" in old or "box-shadow" in old:
                # Exact match for complex patterns
                content = content.replace(old, new)
            else:
                # Standard replacement
                content = content.replace(old, new)
        
        # Additional CSS fixes
        # Fix :root variables if they exist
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
        print(f"Error processing {file_path}: {e}")
        return False

def main():
    """Main function to modernize all HTML files."""
    if not os.path.exists(TEMPLATES_DIR):
        print(f"Templates directory not found: {TEMPLATES_DIR}")
        return
    
    html_files = [f for f in os.listdir(TEMPLATES_DIR) if f.endswith('.html')]
    
    # Skip email templates and base templates
    skip_files = {'base.html', 'univote_base_modern.html', 'email.html', 'admin_notification.html'}
    html_files = [f for f in html_files if f not in skip_files]
    
    modernized = 0
    for html_file in html_files:
        file_path = os.path.join(TEMPLATES_DIR, html_file)
        if modernize_file(file_path):
            print(f"✓ {html_file}")
            modernized += 1
        else:
            print(f"⊘ {html_file} (no changes)")
    
    print(f"\n✅ Modernized {modernized}/{len(html_files)} files with green theme")

if __name__ == '__main__':
    main()
