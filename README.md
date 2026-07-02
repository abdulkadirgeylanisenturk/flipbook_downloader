
# Universal Flipbook Downloader 📚

A modular, open-source tool to download flipbooks from various platforms as complete PDF files!

## Features 🚀
- 🔍 **Platform Detection** - Auto-detects supported flipbook platforms
- 📥 **Downloads all pages** in high quality
- 📝 **Combines into a single PDF** automatically
- 💾 **Saves individual page images** as a backup
- 🎯 **Modular Architecture** - Easy to add support for new platforms!
- 🖥️ **Simple CLI** - Easy to use with command-line interface

## Supported Platforms 🌐

| Platform | Status |
|----------|--------|
| FlipHTML5 | ✅ Fully Supported |
| Issuu | ⏳ Coming Soon |
| Yumpu | ⏳ Coming Soon |
| AnyFlip | ⏳ Coming Soon |

Want support for another platform? Open an issue or submit a pull request!

## Requirements 📦

- Python 3.7+
- Node.js 14+ (for decoding the page information for FlipHTML5)
- The following Python packages (install via `pip install -r requirements.txt`):
  - requests
  - Pillow

## Installation 🛠️

1. **Clone or download** this repository
2. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Make sure Node.js is installed** (check with `node -v`)

## Usage 💻

To download a flipbook, simply run:

```bash
python3 flipbook_downloader.py <FLIPBOOK_URL> [-o OUTPUT_FILENAME] [-p PLATFORM]
```

### Example

```bash
python3 flipbook_downloader.py https://fliphtml5.com/tsyqb/yfju/LIMIT_AYT_DIVAN_EDEBIYATI_SB/ -o my_book.pdf
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `url`     | **Required** - The flipbook URL to download |
| `-o, --output` | Optional - Output PDF filename (default: `flipbook.pdf`) |
| `-p, --platform` | Optional - Explicitly specify platform type (auto-detected if not specified). Currently supported: `fliphtml5` |

## How It Works 🔍

1. **Detects Platform**: Auto-detects which flipbook platform the URL is from
2. **Extracts Book Info**: Retrieves the book's configuration and page metadata
3. **Downloads Pages**: Fetches all high-quality page images from the server
4. **Creates PDF**: Combines all downloaded images into a single, complete PDF file

## Project Structure 📂

```
universal-flipbook-downloader/
├── flipbook_downloader.py   # Main downloader script with modular architecture
├── deString.js              # FlipHTML5's decoding module
├── requirements.txt         # Python dependencies
└── README.md                # This file!
```

## Adding Support for a New Platform 🚧

Want to add support for a new flipbook platform? Here's how:

1. Create a new class that inherits from `FlipbookDownloader`
2. Implement the `download()` method
3. Add detection for your new platform in the `detect_platform()` function
4. Submit a pull request! 🎉

## Troubleshooting ⚠️

### Issue: Node.js is not found
Make sure Node.js is installed and available in your PATH:
```bash
node -v
```
If not, download it from [nodejs.org](https://nodejs.org/).

### Issue: Some pages failed to download
The script will continue even if some pages fail. Check your internet connection and try again.

## Contributing 🤝

Contributions are welcome! Feel free to:
- Add support for new flipbook platforms
- Fix bugs
- Improve documentation
- Suggest new features

## License 📄

MIT License - feel free to use this project for personal or educational purposes.

## Disclaimer ⚖️

This tool is intended for personal use and educational purposes only. Please respect the copyright of the content you download. Do not use this tool to download copyrighted material without permission from the copyright holder.

## Acknowledgments 🙏

- Built with Python and Node.js
- Thanks to all contributors and open-source libraries!

