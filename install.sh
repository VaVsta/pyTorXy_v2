#!/bin/bash
# pyTorXy v2 installer

set -e

echo "pyTorXy v2 Installer"
echo "===================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 not found"
    exit 1
fi

# Install dependencies
echo "Installing Python dependencies..."
pip3 install PyQt6 --quiet

# Check Tor
if ! command -v tor &> /dev/null; then
    echo ""
    echo "Warning: Tor not found"
    echo "Install with: sudo apt install tor"
    echo ""
fi

# Create desktop entry
DESKTOP_FILE="$HOME/.local/share/applications/pytorxy.desktop"
mkdir -p "$(dirname "$DESKTOP_FILE")"

cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Name=pyTorXy
Comment=Modern Tor Proxy Manager
Exec=python3 $(pwd)/pytorxy.py
Icon=utilities-terminal
Terminal=false
Type=Application
Categories=Network;Security;
Keywords=tor;proxy;privacy;
EOF

chmod +x "$DESKTOP_FILE"

# Create symlink in PATH
mkdir -p "$HOME/.local/bin"
ln -sf "$(pwd)/pytorxy.py" "$HOME/.local/bin/pytorxy"

echo ""
echo "Installation complete!"
echo ""
echo "Run with:"
echo "  python3 pytorxy.py"
echo ""
echo "Or from anywhere:"
echo "  pytorxy"
