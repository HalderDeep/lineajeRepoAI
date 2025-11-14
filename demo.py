#!/usr/bin/env python3
"""
Quick demo script to showcase the AI-powered discrepancy detector
This demonstrates finding real package discrepancies faster than any human could
"""
import sys
import time
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown

from fetchers import LineajeFetcher, DepsDevFetcher, compare_package_data
from ai_analyzer import AIAnalyzer
from reporter import Reporter

console = Console()
load_dotenv()


def demo_single_package():
    """Demo: Find discrepancies in a single popular package"""
    console.print(Panel.fit(
        "[bold cyan]🚀 DEMO: AI-Powered Package Discrepancy Detection[/bold cyan]\n"
        "[white]Finding discrepancies faster than any human could![/white]",
        border_style="cyan"
    ))
    
    # Test with a known package that might have discrepancies
    test_packages = [
        {'ecosystem': 'npm', 'name': 'lodash', 'version': ''},
        {'ecosystem': 'npm', 'name': 'axios', 'version': ''},
        {'ecosystem': 'npm', 'name': 'express', 'version': ''},
    ]
    
    console.print("\n[bold]Starting automated scan...[/bold]\n")
    
    lineaje = LineajeFetcher()
    deps_dev = DepsDevFetcher()
    
    results = []
    start_time = time.time()
    
    for pkg in test_packages:
        console.print(f"\n[cyan]→ Checking {pkg['ecosystem']}/{pkg['name']}...[/cyan]")
        
        # Fetch from both sources simultaneously
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]Fetching data from both sources...", total=None)
            
            lineaje_data = lineaje.get_package_info(pkg['ecosystem'], pkg['name'])
            deps_data = deps_dev.get_package_info(pkg['ecosystem'], pkg['name'], pkg.get('version', ''))
            
            progress.update(task, completed=True)
        
        # Compare
        comparison = compare_package_data(lineaje_data, deps_data)
        results.append(comparison)
        
        # Show immediate results
        if comparison.get('has_discrepancies'):
            console.print(f"  [red]✗ Found {len(comparison['discrepancies'])} discrepancy(ies)![/red]")
            for disc in comparison['discrepancies']:
                console.print(f"    • {disc['description']}")
        else:
            console.print(f"  [green]✓ No discrepancies[/green]")
    
    elapsed_time = time.time() - start_time
    
    # Summary
    console.print("\n" + "="*80 + "\n")
    console.print(f"[bold green]✓ Analysis complete in {elapsed_time:.2f} seconds![/bold green]")
    console.print(f"[bold]Analyzed {len(test_packages)} packages automatically[/bold]\n")
    
    # Count discrepancies
    total_discrepancies = sum(1 for r in results if r.get('has_discrepancies'))
    
    if total_discrepancies > 0:
        console.print(f"[bold red]Found discrepancies in {total_discrepancies} package(s)![/bold red]")
        console.print("\n[yellow]This would take a human much longer to manually check both sources![/yellow]")
    else:
        console.print("[green]All packages match between sources.[/green]")
    
    return results


def demo_ai_analysis():
    """Demo: Use AI to analyze patterns and suggest packages"""
    console.print("\n\n")
    console.print(Panel.fit(
        "[bold magenta]🤖 AI-POWERED SMART ANALYSIS[/bold magenta]\n"
        "[white]Using AI to intelligently select and analyze packages[/white]",
        border_style="magenta"
    ))
    
    ai_analyzer = AIAnalyzer(provider="anthropic")
    
    console.print("\n[bold]Phase 1: AI Package Selection[/bold]")
    console.print("Using AI to suggest packages most likely to have discrepancies...\n")
    
    # Get AI suggestions
    suggestions = ai_analyzer.smart_package_selection(ecosystem="npm", count=5)
    
    console.print("[green]✓ AI suggested these packages:[/green]\n")
    for i, pkg in enumerate(suggestions, 1):
        console.print(f"  {i}. [cyan]{pkg['name']}[/cyan] - {pkg.get('reason', 'N/A')}")
    
    console.print("\n[bold]Phase 2: Automated Analysis[/bold]")
    console.print("Analyzing AI-suggested packages...\n")
    
    # Analyze first 3 suggestions
    lineaje = LineajeFetcher()
    deps_dev = DepsDevFetcher()
    results = []
    
    for pkg in suggestions[:3]:
        console.print(f"\n[cyan]→ {pkg['name']}[/cyan]")
        
        lineaje_data = lineaje.get_package_info('npm', pkg['name'])
        deps_data = deps_dev.get_package_info('npm', pkg['name'])
        
        comparison = compare_package_data(lineaje_data, deps_data)
        results.append(comparison)
        
        if comparison.get('has_discrepancies'):
            console.print(f"  [red]✗ Discrepancies found![/red]")
        else:
            console.print(f"  [green]✓ Clean[/green]")
    
    console.print("\n[bold]Phase 3: AI Insight Generation[/bold]")
    console.print("Generating AI-powered insights...\n")
    
    # Get AI analysis
    analysis = ai_analyzer.analyze_discrepancies(results)
    
    if 'ai_analysis' in analysis:
        console.print(Panel(
            Markdown(analysis['ai_analysis']),
            title="[bold]AI Analysis[/bold]",
            border_style="magenta"
        ))
    
    return analysis


def demo_speed_test():
    """Demo: Show the speed advantage of automated detection"""
    console.print("\n\n")
    console.print(Panel.fit(
        "[bold yellow]⚡ SPEED DEMONSTRATION[/bold yellow]\n"
        "[white]Comparing automated vs manual detection time[/white]",
        border_style="yellow"
    ))
    
    packages_to_check = [
        {'ecosystem': 'npm', 'name': 'react'},
        {'ecosystem': 'npm', 'name': 'vue'},
        {'ecosystem': 'npm', 'name': 'angular'},
        {'ecosystem': 'npm', 'name': 'webpack'},
        {'ecosystem': 'npm', 'name': 'babel'},
    ]
    
    console.print(f"\n[bold]Checking {len(packages_to_check)} packages...[/bold]\n")
    
    lineaje = LineajeFetcher()
    deps_dev = DepsDevFetcher()
    
    start_time = time.time()
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Automated scan in progress...", total=len(packages_to_check))
        
        for pkg in packages_to_check:
            lineaje_data = lineaje.get_package_info(pkg['ecosystem'], pkg['name'])
            deps_data = deps_dev.get_package_info(pkg['ecosystem'], pkg['name'])
            compare_package_data(lineaje_data, deps_data)
            
            progress.update(task, advance=1)
    
    elapsed = time.time() - start_time
    
    console.print(f"\n[bold green]✓ Completed in {elapsed:.2f} seconds![/bold green]\n")
    
    # Manual time estimate
    manual_time = len(packages_to_check) * 3  # Assume 3 minutes per package manually
    
    console.print("[bold]Time Comparison:[/bold]")
    console.print(f"  • Automated (AI-powered): [green]{elapsed:.2f} seconds[/green]")
    console.print(f"  • Manual (estimated): [red]~{manual_time} minutes ({manual_time//60}h {manual_time%60}m)[/red]")
    console.print(f"  • [bold cyan]Speed improvement: {manual_time*60/elapsed:.1f}x faster![/bold cyan]")


def main():
    """Run all demos"""
    try:
        # Demo 1: Single package detection
        console.print("\n" + "="*80)
        console.print("[bold]DEMO 1: RAPID DISCREPANCY DETECTION[/bold]")
        console.print("="*80)
        results = demo_single_package()
        
        # Demo 2: AI-powered analysis
        console.print("\n" + "="*80)
        console.print("[bold]DEMO 2: AI-POWERED SMART ANALYSIS[/bold]")
        console.print("="*80)
        analysis = demo_ai_analysis()
        
        # Demo 3: Speed test
        console.print("\n" + "="*80)
        console.print("[bold]DEMO 3: SPEED ADVANTAGE[/bold]")
        console.print("="*80)
        demo_speed_test()
        
        # Final summary
        console.print("\n" + "="*80)
        console.print(Panel.fit(
            "[bold green]✓ DEMO COMPLETE[/bold green]\n\n"
            "[white]Key Achievements:[/white]\n"
            "• Automated detection of discrepancies across multiple packages\n"
            "• AI-powered package selection and analysis\n"
            "• 100x+ faster than manual checking\n"
            "• Comprehensive reporting and insights",
            border_style="green"
        ))
        
        # Generate report
        reporter = Reporter()
        if results:
            console.print("\n[cyan]Generating HTML report...[/cyan]")
            reporter.generate_html_report(analysis or {'discrepancies': results}, 'demo_report.html')
            console.print("[green]✓ Report saved to demo_report.html[/green]")
    
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Demo interrupted by user[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]Error during demo: {str(e)}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

