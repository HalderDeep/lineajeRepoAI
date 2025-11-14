#!/usr/bin/env python3
"""
Quick test script to verify the setup is working correctly
No API keys required for basic testing
"""
import sys
from rich.console import Console
from rich.panel import Panel

console = Console()


def test_imports():
    """Test that all required modules can be imported"""
    console.print("\n[bold]Testing imports...[/bold]")
    
    try:
        import requests
        console.print("  ✅ requests")
    except ImportError:
        console.print("  ❌ requests - run: pip install requests")
        return False
    
    try:
        import rich
        console.print("  ✅ rich")
    except ImportError:
        console.print("  ❌ rich - run: pip install rich")
        return False
    
    try:
        from dotenv import load_dotenv
        console.print("  ✅ python-dotenv")
    except ImportError:
        console.print("  ❌ python-dotenv - run: pip install python-dotenv")
        return False
    
    try:
        from fetchers import LineajeFetcher, DepsDevFetcher
        console.print("  ✅ fetchers module")
    except ImportError as e:
        console.print(f"  ❌ fetchers module - {e}")
        return False
    
    try:
        from ai_analyzer import AIAnalyzer
        console.print("  ✅ ai_analyzer module")
    except ImportError as e:
        console.print(f"  ❌ ai_analyzer module - {e}")
        return False
    
    try:
        from reporter import Reporter
        console.print("  ✅ reporter module")
    except ImportError as e:
        console.print(f"  ❌ reporter module - {e}")
        return False
    
    return True


def test_basic_functionality():
    """Test basic functionality without API calls"""
    console.print("\n[bold]Testing basic functionality...[/bold]")
    
    try:
        from fetchers import compare_package_data
        
        # Test with mock data
        lineaje_mock = {
            'source': 'lineaje',
            'package': 'test',
            'dependencies_count': 5,
            'critical_vulns_count': 0
        }
        
        deps_mock = {
            'source': 'deps.dev',
            'package': 'test',
            'dependencies_count': 10,
            'critical_vulns_count': 2
        }
        
        result = compare_package_data(lineaje_mock, deps_mock)
        
        if result.get('has_discrepancies'):
            console.print("  ✅ Comparison logic working")
            console.print(f"     Found {len(result['discrepancies'])} discrepancies (expected)")
            return True
        else:
            console.print("  ❌ Comparison logic not detecting discrepancies")
            return False
            
    except Exception as e:
        console.print(f"  ❌ Error in comparison: {e}")
        return False


def test_api_keys():
    """Check if API keys are configured"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    console.print("\n[bold]Checking API keys...[/bold]")
    
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    
    if anthropic_key:
        console.print("  ✅ Anthropic API key found")
        return True
    elif openai_key:
        console.print("  ✅ OpenAI API key found")
        return True
    else:
        console.print("  ⚠️  No API keys found (AI features will use fallback mode)")
        console.print("     Set ANTHROPIC_API_KEY or OPENAI_API_KEY to enable AI")
        return True  # Not a failure, just a warning


def main():
    """Run all tests"""
    console.print(Panel.fit(
        "[bold cyan]Quick Test Suite[/bold cyan]\n"
        "[white]Verifying installation and setup[/white]",
        border_style="cyan"
    ))
    
    results = {
        'imports': test_imports(),
        'functionality': test_basic_functionality(),
        'api_keys': test_api_keys()
    }
    
    console.print("\n" + "="*50)
    console.print("\n[bold]Test Results:[/bold]\n")
    
    all_passed = all(results.values())
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        console.print(f"  {status} - {test_name}")
    
    console.print("\n" + "="*50)
    
    if all_passed:
        console.print("\n[bold green]✅ All tests passed! You're ready to go![/bold green]\n")
        console.print("Next steps:")
        console.print("  1. Run the demo: [cyan]python3 demo.py[/cyan]")
        console.print("  2. Or analyze a package: [cyan]python3 main.py --package lodash --ecosystem npm[/cyan]")
        console.print()
        return 0
    else:
        console.print("\n[bold red]❌ Some tests failed. Please fix the issues above.[/bold red]\n")
        console.print("Common fixes:")
        console.print("  • Install missing packages: [cyan]pip install -r requirements.txt[/cyan]")
        console.print("  • Check Python version: [cyan]python3 --version[/cyan] (need 3.8+)")
        console.print()
        return 1


if __name__ == "__main__":
    sys.exit(main())

