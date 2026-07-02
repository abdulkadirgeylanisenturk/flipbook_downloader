
#!/usr/bin/env python3
"""
Universal Flipbook Downloader
A modular tool to download flipbooks from various platforms as PDF files
"""

import requests
import re
import os
import json
import subprocess
import tempfile
from PIL import Image
from io import BytesIO
from urllib.parse import urlparse


class FlipbookDownloader:
    """Base class for all flipbook downloaders"""
    
    def __init__(self, url, output_filename="flipbook.pdf"):
        self.url = url
        self.output_filename = output_filename
        self.images = []
    
    def download(self):
        """Main method to download the flipbook - must be overridden by subclasses"""
        raise NotImplementedError("Subclasses must implement this method")
    
    def create_pdf(self):
        """Combine downloaded images into a PDF file"""
        print(f"📝 Creating PDF: {self.output_filename}")
        
        if self.images:
            self.images[0].save(
                self.output_filename,
                save_all=True,
                append_images=self.images[1:]
            )
            print(f"✅ PDF saved successfully: {self.output_filename}")
        else:
            print("❌ No images to create PDF with!")


class FlipHTML5Downloader(FlipbookDownloader):
    """Downloader for FlipHTML5 flipbooks"""
    
    def __init__(self, url, output_filename="flipbook.pdf"):
        super().__init__(url, output_filename)
        self.book_url = None
        self.pages = []
    
    def extract_book_info(self):
        """Extract the necessary book information from a FlipHTML5 URL"""
        print("🔍 Extracting book information...")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(self.url, headers=headers)
        response.raise_for_status()
        
        # Extract book ID parts from URL or page
        parsed = urlparse(self.url)
        path_parts = [p for p in parsed.path.split('/') if p]
        if len(path_parts) >= 2:
            book_id1, book_id2 = path_parts[-2], path_parts[-1]
            self.book_url = f"https://online.fliphtml5.com/{book_id1}/{book_id2}/"
        else:
            raise ValueError("Could not extract book information from URL")
        
        print(f"✅ Found book: {self.book_url}")
    
    def get_config(self):
        """Retrieve and parse the book's config.js file"""
        print("📦 Fetching book configuration...")
        config_url = f"{self.book_url}javascript/config.js"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(config_url, headers=headers)
        response.raise_for_status()
        
        # Extract JSON from config.js
        text = response.text
        start = text.find('{')
        end = text.rfind('}') + 1
        return json.loads(text[start:end])
    
    def decode_pages(self, encoded_pages):
        """Decode the fliphtml5_pages string using deString.js"""
        print("🔓 Decoding page information...")
        
        # Create a temporary Node.js script to decode
        decode_script = """
const fs = require('fs');

// Mock browser globals
global.window = global;

// Read and execute deString.js
const deStringCode = fs.readFileSync('deString.js', 'utf8');
eval(deStringCode);

function utf8ToString(ptr) {
  let str = '';
  let i = ptr;
  const heap = Module.HEAPU8;
  while (heap[i] !== 0) {
    const byte1 = heap[i++];
    if (byte1 < 0x80) {
      str += String.fromCharCode(byte1);
    } else if ((byte1 & 0xe0) === 0xc0) {
      const byte2 = heap[i++];
      str += String.fromCharCode(((byte1 & 0x1f) << 6) | (byte2 & 0x3f));
    } else if ((byte1 & 0xf0) === 0xe0) {
      const byte2 = heap[i++];
      const byte3 = heap[i++];
      str += String.fromCharCode(((byte1 & 0x0f) << 12) | ((byte2 & 0x3f) << 6) | (byte3 & 0x3f));
    } else if ((byte1 & 0xf8) === 0xf0) {
      const byte2 = heap[i++];
      const byte3 = heap[i++];
      const byte4 = heap[i++];
      let codepoint = (((byte1 & 0x07) << 0x12) | ((byte2 & 0x3f) << 0x0c) | ((byte3 & 0x3f) << 0x06) | (byte4 & 0x3f));
      codepoint -= 0x10000;
      str += String.fromCharCode(0xd800 + (codepoint >> 10), 0xdc00 + (codepoint & 0x3ff));
    }
  }
  return str;
}

function decodePages(encoded) {
  // Encode string to bytes and write to memory
  const encoder = new TextEncoder();
  const bytes = encoder.encode(encoded);
  const len = bytes.length + 1;
  const ptr = Module._malloc(len);
  Module.HEAPU8.set(bytes, ptr);
  Module.HEAPU8[ptr + bytes.length] = 0;
  
  const resultPtr = Module._DeString(ptr);
  const result = utf8ToString(resultPtr);
  
  Module._free(ptr);
  
  return result;
}

// Execute decoding
const encoded = process.argv[2];
const decoded = decodePages(encoded);

// Clean up decoded JSON
const lastBracket = decoded.lastIndexOf(']');
const cleaned = decoded.substring(0, lastBracket + 1);

console.log(cleaned);
"""
        
        # Write temp script
        with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
            f.write(decode_script)
            temp_script_path = f.name
        
        try:
            # Run Node.js script to decode
            result = subprocess.run(
                ['node', temp_script_path, encoded_pages],
                capture_output=True,
                text=True,
                check=True
            )
            
            self.pages = json.loads(result.stdout.strip())
            print(f"✅ Decoded {len(self.pages)} pages")
        finally:
            # Cleanup temp file
            os.unlink(temp_script_path)
    
    def download_pages(self):
        """Download all pages from the flipbook"""
        print(f"📥 Downloading {len(self.pages)} pages...")
        
        images_dir = "flipbook_images"
        if not os.path.exists(images_dir):
            os.makedirs(images_dir)
        
        for i, page in enumerate(self.pages):
            if "n" in page and len(page["n"]) > 0:
                img_path = page["n"][0].lstrip("./")
                img_url = self.book_url + img_path
                
                try:
                    response = requests.get(img_url, timeout=60)
                    response.raise_for_status()
                    
                    img = Image.open(BytesIO(response.content))
                    
                    # Convert to RGB for PDF
                    if img.mode in ("RGBA", "P"):
                        img = img.convert("RGB")
                    
                    self.images.append(img)
                    img.save(os.path.join(images_dir, f"page_{i+1:03d}.webp"))
                    
                    if (i + 1) % 20 == 0 or i == len(self.pages)-1:
                        print(f"   Downloaded page {i+1}/{len(self.pages)}")
                except Exception as e:
                    print(f"⚠️  Failed to download page {i+1}: {e}")
    
    def download(self):
        """Complete download process for FlipHTML5"""
        print("="*60)
        print("📖 FlipHTML5 Downloader")
        print("="*60)
        
        self.extract_book_info()
        config = self.get_config()
        self.decode_pages(config["fliphtml5_pages"])
        self.download_pages()
        self.create_pdf()
        
        print("\n🎉 Done! Enjoy your book!")


def detect_platform(url):
    """Detect which platform a flipbook URL belongs to"""
    if "fliphtml5.com" in url:
        return "fliphtml5"
    # Add more platforms here in the future (issuu, yumpu, etc.)
    return None


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Download flipbooks from various platforms as PDF files"
    )
    parser.add_argument(
        "url",
        help="The flipbook URL to download"
    )
    parser.add_argument(
        "-o", "--output",
        default="flipbook.pdf",
        help="Output PDF filename (default: flipbook.pdf)"
    )
    parser.add_argument(
        "-p", "--platform",
        help="Platform type (auto-detected if not specified). Currently supported: fliphtml5",
        choices=["fliphtml5"]
    )
    
    args = parser.parse_args()
    
    # Detect or use specified platform
    platform = args.platform or detect_platform(args.url)
    if not platform:
        print(f"❌ Could not detect platform for URL: {args.url}")
        print("   Currently supported platform: fliphtml5")
        exit(1)
    
    print("="*60)
    print(f"📖 Universal Flipbook Downloader - Platform: {platform}")
    print("="*60)
    
    try:
        if platform == "fliphtml5":
            downloader = FlipHTML5Downloader(args.url, args.output)
            downloader.download()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

