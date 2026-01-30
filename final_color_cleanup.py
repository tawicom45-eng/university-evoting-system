#!/usr/bin/env python3
"""
Final cleanup - fix remaining old color variables in gradient/mixed contexts.
"""

import os
import re

TEMPLATES_DIR = "/home/kipruto/Desktop/vote/university_evoting/templates/accounts"

def fix_remaining_colors(content):
    """Fix remaining old color variable references."""
    
    # More aggressive replacements for gradients
    fixes = [
        # Gradient patterns with old variables
        ('linear-gradient(135deg, var(--secondary-blue) 0%, var(--primary-blue) 100%)', 'var(--accent)'),
        ('linear-gradient(135deg, var(--secondary-blue)', 'linear-gradient(135deg, var(--accent)'),
        ('linear-gradient(135deg, #3498db', 'linear-gradient(135deg, var(--accent)'),
        
        # Direct references in quotes or without context
        ('color: var(--primary-blue)', 'color: var(--primary)'),
        ('color: var(--secondary-blue)', 'color: var(--accent)'),
        ('color: var(--accent-gold)', 'color: var(--warning-yellow)'),
        ('color: var(--dark-gray)', 'color: var(--text-secondary)'),
        ('color: var(--light-gray)', 'color: var(--light-bg)'),
        
        # Background references
        ('background: var(--secondary-blue)', 'background: var(--accent)'),
        ('background: var(--primary-blue)', 'background: var(--primary)'),
        ('background: var(--light-gray)', 'background: var(--light-bg)'),
        
        # Border references
        ('border: var(--secondary-blue)', 'border: var(--accent)'),
        ('border-color: var(--secondary-blue)', 'border-color: var(--accent)'),
        ('border-bottom: var(--secondary-blue)', 'border-bottom: var(--accent)'),
        ('border-left-color: var(--secondary-blue)', 'border-left-color: var(--accent)'),
        ('border-left: var(--secondary-blue)', 'border-left: var(--accent)'),
        ('border-top: var(--secondary-blue)', 'border-top: var(--accent)'),
        
        # Box shadow with old colors
        ('rgba(52, 152, 219, ', 'rgba(16, 185, 129, '),
        ('rgba(41, 128, 185, ', 'rgba(16, 185, 129, '),
    ]
    
    for old, new in fixes:
        content = content.replace(old, new)
    
    return content

def process_file(file_path):
    """Process a single file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        content = fix_remaining_colors(content)
        
        if content != original:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return False

def main():
    """Main function."""
    files_to_fix = [
        'accessible_voting.html',
        'admin_audit_logs.html',
        'candidate_details.html',
        'candidate_list.html',
        'election_list.html',
        'login.html',
    ]
    
    print("🔧 Fixing remaining color references...\n")
    
    for filename in files_to_fix:
        file_path = os.path.join(TEMPLATES_DIR, filename)
        if os.path.exists(file_path):
            if process_file(file_path):
                print(f"✓ Fixed {filename}")
            else:
                print(f"⊘ {filename} (no changes needed)")
    
    print("\n✅ Cleanup complete!")

if __name__ == '__main__':
    main()
