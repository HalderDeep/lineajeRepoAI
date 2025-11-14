#!/bin/bash

# Quick Start Script for Package Discrepancy Detector
# This script helps you get started quickly

echo "🔍 Package Discrepancy Detector - Quick Start"
echo "=============================================="
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not found"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "✓ Python found: $(python3 --version)"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

echo ""
echo "🔧 Activating virtual environment..."
source venv/bin/activate

echo ""
echo "📚 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✓ Dependencies installed"

echo ""
echo "🔑 API Key Setup"
echo "---------------"

# Check for API keys
if [ -z "$ANTHROPIC_API_KEY" ] && [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  No API keys found in environment"
    echo ""
    echo "You need either:"
    echo "  1. Anthropic API key (Claude) - Recommended"
    echo "  2. OpenAI API key (GPT-4)"
    echo ""
    read -p "Do you have an Anthropic API key? (y/n): " has_anthropic
    
    if [ "$has_anthropic" = "y" ]; then
        read -p "Enter your Anthropic API key: " api_key
        export ANTHROPIC_API_KEY="$api_key"
        export AI_PROVIDER="anthropic"
        echo "✓ Anthropic API key set"
    else
        read -p "Do you have an OpenAI API key? (y/n): " has_openai
        if [ "$has_openai" = "y" ]; then
            read -p "Enter your OpenAI API key: " api_key
            export OPENAI_API_KEY="$api_key"
            export AI_PROVIDER="openai"
            echo "✓ OpenAI API key set"
        else
            echo ""
            echo "⚠️  Warning: Running without AI will use fallback mode"
            echo "You can still detect discrepancies, but without AI insights"
            echo ""
        fi
    fi
else
    echo "✓ API key found in environment"
fi

echo ""
echo "🎯 Ready to go!"
echo "==============="
echo ""
echo "Choose an option:"
echo ""
echo "  1. Run quick demo (recommended)"
echo "  2. Analyze a specific package"
echo "  3. Use AI to suggest and analyze packages"
echo "  4. Exit and run commands manually"
echo ""

read -p "Enter your choice (1-4): " choice

case $choice in
    1)
        echo ""
        echo "🚀 Running demo..."
        python3 demo.py
        ;;
    2)
        echo ""
        read -p "Enter ecosystem (npm/pypi/maven): " ecosystem
        read -p "Enter package name: " package
        echo ""
        echo "🔍 Analyzing $ecosystem/$package..."
        python3 main.py --ecosystem "$ecosystem" --package "$package" --report
        ;;
    3)
        echo ""
        read -p "Enter ecosystem (npm/pypi/maven): " ecosystem
        read -p "How many packages to analyze? (default: 5): " count
        count=${count:-5}
        echo ""
        echo "🤖 Using AI to suggest and analyze $count packages..."
        python3 main.py --ai-suggest --ecosystem "$ecosystem" --count "$count" --report
        ;;
    4)
        echo ""
        echo "📖 Manual Usage Examples:"
        echo ""
        echo "  # Single package:"
        echo "  python3 main.py --ecosystem npm --package lodash --report"
        echo ""
        echo "  # AI-suggested packages:"
        echo "  python3 main.py --ai-suggest --count 10 --report"
        echo ""
        echo "  # From package list:"
        echo "  python3 main.py --packages-file package_list.json --report"
        echo ""
        echo "  # Quick demo:"
        echo "  python3 demo.py"
        echo ""
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "✓ Done!"
echo ""
echo "Tip: Results are saved as HTML reports you can view in your browser"

