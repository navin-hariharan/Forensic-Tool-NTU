<div align="center">

# 🔍🖼️ HIDDEN IMAGE FORORENSICS TOOL

### Advanced Digital Evidence Extraction | Multi-Format Scanner | Real-Time Analysis

<img src="https://readme-typing-svg.herokuapp.com?font=Fira+Code&size=32&duration=3000&pause=1200&color=00F7FF&center=true&vCenter=true&width=800&height=100&lines=Find+Hidden+Images+Inside+ANY+File!;Digital+Forensics+Made+Easy;Detect+Embedded+JPEGs+Across+All+Formats;Automated+Stego+%26+Container+Analysis" alt="Typing SVG" />

<br>

[![GitHub Stars](https://img.shields.io/github/stars/navin-hariharan/HIDDEN-IMAGE-FORENSICS?style=for-the-badge&color=yellow&logo=github)](https://github.com/navin-hariharan/HIDDEN-IMAGE-FORENSICS/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/navin-hariharan/HIDDEN-IMAGE-FORENSICS?style=for-the-badge&color=blue&logo=github)](https://github.com/navin-hariharan/HIDDEN-IMAGE-FORENSICS/network/members)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python)](https://python.org)
[![Forensics Tool](https://img.shields.io/badge/Forensics-Tool-FF6B6B?style=for-the-badge&logo=shield-check)](https://github.com/navin-hariharan/HIDDEN-IMAGE-FORENSICS)
[![Windows Executable](https://img.shields.io/badge/Windows-Executable-0078D6?style=for-the-badge&logo=windows)](https://github.com/navin-hariharan/HIDDEN-IMAGE-FORENSICS/releases)

</div>

## 📋 Overview

This advanced forensic tool performs deep scanning of **any file type** to locate hidden JPEG images using multiple detection methods. Designed for digital forensics professionals, security researchers, and incident responders, it provides a seamless interface for extracting embedded visual evidence.

## 🎯 Key Capabilities

The tool can detect hidden JPEGs in various scenarios:

| Scenario                | Description                               |
| ----------------------- | ----------------------------------------- |
| **Embedded Containers** | Inside ZIP, DOCX, PDF, RAR archives       |
| **Renamed Files**       | JPEGs disguised with different extensions |
| **Raw Bytes**           | Hidden within binary data streams         |
| **Steganography**       | Concealed in steganographic containers    |
| **Fragmented Data**     | Split across non-image files              |
| **Disk Images**         | Buried within .dd, .img, .iso files       |
| **Unknown Formats**     | Within custom binary structures           |

## ✨ Features

### 🧬 **Multi-Layer Scan Engine**

- Raw byte analysis with signature detection
- Automatic recovery of partially corrupted images
- Full JPEG structure validation
- Support for nested/embedded formats
- Intelligent stopping on first valid find

### 🖥️ **Modern Graphical Interface**

- **Framework**: Pygame-based UI
- **Window Management**: Resizable + full-screen toggle (F11)
- **File Management**: Integrated file selector
- **Process Control**: Start/Stop/Clear controls
- **Real-time Logs**: Scrollable, clipped output display
- **Live Preview**: Automatic image rendering upon detection

### ⚡ **Performance Optimizations**

- **True Parallel Processing**: UI remains responsive during scans
- **Isolated Worker Process**: Separate scanning process prevents UI freeze
- **Instant Termination**: Scanning halts immediately upon successful extraction
- **Memory Efficient**: Only extracts and displays found images

## 🚀 Quick Start

### For End Users

1. Download the latest `.exe` from the [Releases](https://github.com/navin-hariharan/Forensic-Tool-NTU/releases) page
2. Run the application (no installation required)
3. Select a file to scan
4. View results in real-time

### For Developers

```bash
git clone https://github.com/navin-hariharan/HIDDEN-IMAGE-FORENSICS.git
cd HIDDEN-IMAGE-FORENSICS
# Install dependencies if running from source
pip install -r requirements.txt
```
