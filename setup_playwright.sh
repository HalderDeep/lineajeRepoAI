#!/bin/bash

echo "🎭 Setting up Playwright for Lineaje Web Scraping"
echo "=================================================="
echo ""

# Check if virtual environment is activated
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "⚠️  Virtual environment not detected"
    echo "Activating virtual environment..."
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
    else
        echo "❌ Virtual environment not found. Please run:"
        echo "   python3 -m venv venv"
        echo "   source venv/bin/activate"
        exit 1
    fi
fi

echo "✓ Virtual environment active"
echo ""

# Install Playwright
echo "📦 Installing Playwright..."
pip install playwright

echo ""
echo "🌐 Installing Chromium browser..."
python -m playwright install chromium

echo ""
echo "✅ Playwright setup complete!"
echo ""
echo "You can now run the scraper with:"
echo "  python web_scraper_lineaje.py"
echo ""
echo "Or run the full demo:"
echo "  python demo.py"

