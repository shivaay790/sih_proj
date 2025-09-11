#!/usr/bin/env python3
"""
Script to download company logos for the partner organizations
"""

import requests
import os
from urllib.parse import urlparse

def download_logo(url, filename):
    """Download a logo from URL and save it to the assets folder"""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Create assets directory if it doesn't exist
        assets_dir = "frontend/public/assets"
        os.makedirs(assets_dir, exist_ok=True)
        
        # Save the image
        filepath = os.path.join(assets_dir, filename)
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        print(f"✅ Downloaded: {filename}")
        return True
    except Exception as e:
        print(f"❌ Failed to download {filename}: {e}")
        return False

def main():
    """Download all company logos"""
    print("🚀 Starting logo downloads for partner organizations...")
    
    # Company logo URLs (you may need to update these with current URLs)
    logos = {
        'tcs_logo.png': 'https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/TCS_logo.svg/200px-TCS_logo.svg.png',
        'hdfc_logo.png': 'https://upload.wikimedia.org/wikipedia/commons/thumb/5/5a/HDFC_Bank_Logo.svg/200px-HDFC_Bank_Logo.svg.png',
        'infosys_logo.png': 'https://upload.wikimedia.org/wikipedia/commons/thumb/9/95/Infosys_logo.svg/200px-Infosys_logo.svg.png',
        'wipro_logo.png': 'https://upload.wikimedia.org/wikipedia/commons/thumb/2/26/Wipro_logo.svg/200px-Wipro_logo.svg.png',
        'ibm_logo.png': 'https://upload.wikimedia.org/wikipedia/commons/thumb/5/51/IBM_logo.svg/200px-IBM_logo.svg.png',
        'sjvn_logo.png': 'https://www.sjvn.nic.in/images/sjvn-logo.png',
        'nse_logo.png': 'https://upload.wikimedia.org/wikipedia/commons/thumb/7/7a/National_Stock_Exchange_of_India_logo.svg/200px-National_Stock_Exchange_of_India_logo.svg.png',
        'abc_logo.png': 'https://via.placeholder.com/200x100/cccccc/666666?text=ABC',  # Placeholder
        'divi_logo.png': 'https://www.divislaboratories.com/images/divi-logo.png',
        'irfc_logo.png': 'https://www.irfc.nic.in/images/irfc-logo.png',
        'ltimindtree_logo.png': 'https://www.ltimindtree.com/images/ltimindtree-logo.png',
        'zoho_logo.png': 'https://www.zoho.com/images/zoho-logo.png',
        'acc_logo.png': 'https://www.acclimited.com/images/acc-logo.png'
    }
    
    print(f"📋 Downloading {len(logos)} company logos...")
    
    success_count = 0
    for filename, url in logos.items():
        if download_logo(url, filename):
            success_count += 1
    
    print(f"\n📊 Download Summary:")
    print(f"✅ Successfully downloaded: {success_count}/{len(logos)} logos")
    print(f"❌ Failed downloads: {len(logos) - success_count}")
    
    if success_count < len(logos):
        print("\n⚠️ Some logos failed to download. You may need to:")
        print("1. Find alternative URLs for the failed logos")
        print("2. Download them manually and place in frontend/public/assets/")
        print("3. Use placeholder images temporarily")

if __name__ == "__main__":
    main()
