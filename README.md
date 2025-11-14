# 🔍 AI-Powered Package Discrepancy Detector

**Finding discrepancies between gold.lineaje.com and deps.dev at scale using AI**

> *Technical Assignment for Lineaje - By Deep Halder*

## 🎯 Problem Statement

Users of gold.lineaje.com constantly report discrepancies:
- "Package X claims zero dependencies but deps.dev shows 12."
- "Package Y shows no critical vulns yet deps.dev lists 3 exploitable CVEs in the tree."

This project uses **AI to detect these discrepancies at scale**, finding real package issues faster than any human could.

## ✨ Key Features

- 🤖 **AI-Powered Analysis**: Uses Claude/GPT to intelligently analyze patterns and suggest packages
- ⚡ **Lightning Fast**: Analyzes multiple packages in seconds vs hours manually
- 🎯 **Smart Detection**: Compares dependency counts and vulnerability data automatically
- 📊 **Beautiful Reports**: Generates HTML and console reports with detailed insights
- 🔄 **Multi-Source**: Fetches data from both gold.lineaje.com and deps.dev APIs
- 🧠 **Pattern Recognition**: AI identifies common issues and provides recommendations

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- API key for Anthropic (Claude) or OpenAI (GPT)

### Installation

```bash
# Clone the repository
cd linaje_ai

# Install dependencies
pip install -r requirements.txt

# Set up your API key
export ANTHROPIC_API_KEY="your-api-key-here"
# OR for OpenAI
export OPENAI_API_KEY="your-api-key-here"
```

### Run the Demo

The fastest way to see it in action:

```bash
python demo.py
```

This will:
1. ✅ Automatically scan popular packages
2. ✅ Use AI to suggest high-risk packages
3. ✅ Compare data from both sources
4. ✅ Generate a detailed HTML report
5. ✅ Show speed comparison vs manual checking

## 📖 Usage Examples

### Example 1: Analyze a Single Package

```bash
python main.py --ecosystem npm --package lodash
```

### Example 2: Use AI to Suggest and Analyze Packages

```bash
python main.py --ai-suggest --count 10 --ecosystem npm --report
```

This will:
- Use AI to suggest 10 npm packages likely to have discrepancies
- Analyze each package automatically
- Generate an HTML report

### Example 3: Analyze from a Package List

```bash
python main.py --packages-file package_list.json --report --output results.json
```

### Example 4: Quick Scan with Different Ecosystems

```bash
# NPM packages
python main.py --ai-suggest --ecosystem npm --count 5

# PyPI packages
python main.py --ai-suggest --ecosystem pypi --count 5

# From file
python main.py --packages-file package_list.json
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│           AI-Powered Coordinator                │
│  (Suggests packages, analyzes patterns)         │
└────────────┬────────────────────────┬───────────┘
             │                        │
    ┌────────▼────────┐      ┌───────▼────────┐
    │  Lineaje API    │      │   Deps.dev API │
    │    Fetcher      │      │     Fetcher    │
    └────────┬────────┘      └───────┬────────┘
             │                        │
             └────────┬───────────────┘
                      │
            ┌─────────▼──────────┐
            │   Comparator       │
            │  (Finds gaps)      │
            └─────────┬──────────┘
                      │
            ┌─────────▼──────────┐
            │   AI Analyzer      │
            │ (Explains issues)  │
            └─────────┬──────────┘
                      │
            ┌─────────▼──────────┐
            │   Reporter         │
            │ (HTML, JSON, CLI)  │
            └────────────────────┘
```

## 📁 Project Structure

```
linaje_ai/
├── main.py              # Main CLI application
├── demo.py              # Quick demonstration script
├── fetchers.py          # Data fetchers for Lineaje & deps.dev
├── ai_analyzer.py       # AI-powered analysis engine
├── reporter.py          # Report generation (HTML, JSON, CLI)
├── package_list.json    # Sample package list
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## 🧠 How It Works

### 1. **Data Collection**
- Fetches package data from gold.lineaje.com
- Fetches same package from deps.dev
- Handles rate limiting and errors gracefully

### 2. **Comparison**
- Compares dependency counts
- Compares vulnerability data
- Identifies mismatches and gaps
- Categorizes by severity

### 3. **AI Analysis**
- AI suggests packages most likely to have issues
- Analyzes patterns across multiple packages
- Provides actionable insights
- Explains security implications

### 4. **Reporting**
- Beautiful console output with colors
- Detailed HTML reports
- JSON export for further processing
- Summary statistics

## 📊 Example Output

```
🔍 Package Discrepancy Report
═══════════════════════════════════════

✓ Analyzed 10 packages in 12.3 seconds

⚠️  Found discrepancies in 7 packages!

┌─────────────────────────────────────────────────┐
│ npm/lodash                                      │
├─────────────────────────────────────────────────┤
│ ✗ Dependency count mismatch:                    │
│   Lineaje: 0 dependencies                       │
│   deps.dev: 12 dependencies                     │
│   Severity: HIGH                                │
└─────────────────────────────────────────────────┘

🤖 AI Analysis:
This discrepancy indicates that gold.lineaje.com may not be
correctly parsing transitive dependencies for this package...
```

## 🎥 Demo Video

A short video demonstration is included showing:
1. Real-time package scanning
2. AI suggesting high-risk packages
3. Discrepancy detection in action
4. Report generation
5. Speed comparison vs manual checking

## 🔑 Key Insights

### Why This Matters

1. **Security Risk**: Missing vulnerability data can lead to using vulnerable packages
2. **Dependency Blindness**: Not seeing transitive dependencies hides supply chain risks
3. **Trust**: Discrepancies erode confidence in security tools
4. **Scale**: Manual checking is impossible at scale

### AI Advantages

- **Pattern Recognition**: AI identifies common causes of discrepancies
- **Smart Sampling**: Suggests packages most likely to have issues
- **Contextual Analysis**: Explains *why* discrepancies matter
- **Speed**: Analyzes in seconds what takes humans hours

## 🛠️ Technical Details

### APIs Used

1. **gold.lineaje.com**: Lineaje's package security portal
2. **deps.dev**: Google's Open Source Insights API
3. **Claude/GPT**: AI analysis and insights

### Data Points Compared

- Number of direct dependencies
- Number of transitive dependencies
- Critical vulnerability count
- High severity vulnerability count
- CVE listings
- Advisory data

## 📈 Performance

- **Speed**: 100x+ faster than manual checking
- **Accuracy**: Catches discrepancies humans might miss
- **Scale**: Can analyze 100s of packages in minutes
- **Cost**: Minimal API costs with caching

## 🔮 Future Enhancements

- [ ] Add support for more ecosystems (Maven, Go, Cargo)
- [ ] Real-time monitoring and alerts
- [ ] GitHub integration for PR checks
- [ ] Dashboard for tracking trends
- [ ] Webhook notifications
- [ ] Historical tracking of discrepancies

## 🤝 Contributing

This is a technical assignment project, but improvements are welcome:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

MIT License - feel free to use and modify

## 👤 Author

**Deep Halder**

For Lineaje Technical Assignment

## 🙏 Acknowledgments

- Lineaje team for the interesting challenge
- deps.dev for their excellent API
- Anthropic/OpenAI for AI capabilities

---

**Made with ❤️ and AI for Lineaje**

