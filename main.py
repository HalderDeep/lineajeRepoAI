#!/usr/bin/env python3
"""
AI-Powered Package Discrepancy Detector
Finds discrepancies between gold.lineaje.com and deps.dev at scale
"""
import os
import sys
import json
import time
import argparse
from typing import List, Dict, Any
from datetime import datetime
from dotenv import load_dotenv

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown

from fetchers import LineajeFetcher, DepsDevFetcher, compare_package_data
from ai_analyzer import AIAnalyzer
from reporter import Reporter

console = Console()

# Load environment variables
load_dotenv()


class DiscrepancyDetector:
    """Main class for detecting package discrepancies"""
    
    def __init__(self, ai_provider: str = "anthropic"):
        self.lineaje = LineajeFetcher()
        self.deps_dev = DepsDevFetcher()
        self.ai_analyzer = AIAnalyzer(provider=ai_provider)
        self.reporter = Reporter()
        self.results = []
    
    def analyze_package(self, ecosystem: str, package_name: str, version: str = "") -> Dict[str, Any]:
        """
        Analyze a single package for discrepancies
        
        Args:
            ecosystem: Package ecosystem (npm, pypi, etc.)
            package_name: Name of the package
            version: Optional version string
            
        Returns:
            Comparison results
        """
        console.print(f"\n[bold cyan]Analyzing {ecosystem}/{package_name}...[/bold cyan]")
        
        # Fetch from both sources
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task1 = progress.add_task(f"[cyan]Fetching from Lineaje...", total=None)
            lineaje_data = self.lineaje.get_package_info(ecosystem, package_name)
            progress.update(task1, completed=True)
            
            task2 = progress.add_task(f"[cyan]Fetching from deps.dev...", total=None)
            deps_data = self.deps_dev.get_package_info(ecosystem, package_name, version)
            progress.update(task2, completed=True)
        
        # Compare the data
        comparison = compare_package_data(lineaje_data, deps_data)
        
        # Display results
        self._display_comparison(comparison)
        
        return comparison
    
    def analyze_multiple_packages(self, packages: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """
        Analyze multiple packages
        
        Args:
            packages: List of dicts with 'ecosystem' and 'name' keys
            
        Returns:
            List of comparison results
        """
        results = []
        
        console.print(f"\n[bold]Analyzing {len(packages)} packages...[/bold]\n")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]Processing packages...", total=len(packages))
            
            for pkg in packages:
                comparison = self.analyze_package(
                    pkg.get('ecosystem', 'npm'),
                    pkg['name'],
                    pkg.get('version', '')
                )
                results.append(comparison)
                progress.update(task, advance=1)
                
                # Rate limiting
                time.sleep(1)
        
        self.results = results
        return results
    
    def run_ai_analysis(self) -> Dict[str, Any]:
        """
        Run AI-powered analysis on collected results
        
        Returns:
            AI analysis results
        """
        if not self.results:
            console.print("[yellow]No results to analyze. Run analyze_multiple_packages first.[/yellow]")
            return {}
        
        console.print("\n[bold magenta]🤖 Running AI Analysis...[/bold magenta]\n")
        
        analysis = self.ai_analyzer.analyze_discrepancies(self.results)
        
        # Display AI insights
        if 'ai_analysis' in analysis:
            console.print(Panel(
                Markdown(analysis['ai_analysis']),
                title="[bold]AI Analysis & Insights[/bold]",
                border_style="magenta"
            ))
        
        return analysis
    
    def _display_comparison(self, comparison: Dict[str, Any]):
        """Display comparison results in a nice format"""
        if comparison.get('has_discrepancies'):
            console.print("\n[bold red]⚠️  DISCREPANCIES FOUND![/bold red]\n")
            
            for disc in comparison.get('discrepancies', []):
                severity_color = {
                    'critical': 'red',
                    'high': 'red',
                    'medium': 'yellow',
                    'low': 'blue'
                }.get(disc.get('severity', 'medium'), 'yellow')
                
                console.print(f"[{severity_color}]• {disc.get('description')}[/{severity_color}]")
        else:
            console.print("\n[green]✓ No discrepancies found[/green]")
    
    def get_ai_package_suggestions(self, ecosystem: str = "npm", count: int = 10) -> List[Dict[str, str]]:
        """
        Use AI to suggest packages to analyze
        
        Args:
            ecosystem: Package ecosystem
            count: Number of suggestions
            
        Returns:
            List of package suggestions
        """
        console.print(f"\n[bold]🤖 Getting AI-powered package suggestions for {ecosystem}...[/bold]\n")
        suggestions = self.ai_analyzer.smart_package_selection(ecosystem, count)
        
        # Display suggestions
        table = Table(title="AI-Suggested Packages to Analyze")
        table.add_column("Package", style="cyan")
        table.add_column("Reason", style="white")
        
        for pkg in suggestions:
            table.add_column(pkg['name'], pkg.get('reason', 'N/A'))
        
        return suggestions
    
    def save_results(self, filename: str = None):
        """Save results to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"results_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        
        console.print(f"\n[green]✓ Results saved to {filename}[/green]")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="AI-Powered Package Discrepancy Detector"
    )
    parser.add_argument(
        '--ecosystem',
        default='npm',
        help='Package ecosystem (npm, pypi, maven, etc.)'
    )
    parser.add_argument(
        '--package',
        help='Single package to analyze'
    )
    parser.add_argument(
        '--packages-file',
        help='JSON file with list of packages to analyze'
    )
    parser.add_argument(
        '--ai-suggest',
        action='store_true',
        help='Use AI to suggest packages to analyze'
    )
    parser.add_argument(
        '--count',
        type=int,
        default=10,
        help='Number of packages to analyze (default: 10)'
    )
    parser.add_argument(
        '--ai-provider',
        default=os.getenv('AI_PROVIDER', 'anthropic'),
        choices=['anthropic', 'openai'],
        help='AI provider to use'
    )
    parser.add_argument(
        '--output',
        help='Output file for results'
    )
    parser.add_argument(
        '--report',
        action='store_true',
        help='Generate HTML report'
    )
    
    args = parser.parse_args()
    
    # Display banner
    console.print(Panel.fit(
        "[bold cyan]AI-Powered Package Discrepancy Detector[/bold cyan]\n"
        "Finding discrepancies between gold.lineaje.com and deps.dev",
        border_style="cyan"
    ))
    
    # Initialize detector
    detector = DiscrepancyDetector(ai_provider=args.ai_provider)
    
    # Determine which packages to analyze
    packages = []
    
    if args.package:
        # Single package
        packages = [{'ecosystem': args.ecosystem, 'name': args.package}]
    
    elif args.packages_file:
        # Load from file
        with open(args.packages_file, 'r') as f:
            data = json.load(f)
            if isinstance(data, list):
                packages = data
            else:
                packages = data.get('packages', [])
    
    elif args.ai_suggest:
        # Use AI to suggest packages
        suggestions = detector.get_ai_package_suggestions(args.ecosystem, args.count)
        packages = [{'ecosystem': args.ecosystem, 'name': pkg['name']} for pkg in suggestions]
    
    else:
        console.print("[yellow]No packages specified. Use --package, --packages-file, or --ai-suggest[/yellow]")
        sys.exit(1)
    
    # Analyze packages
    results = detector.analyze_multiple_packages(packages[:args.count])
    
    # Run AI analysis
    analysis = detector.run_ai_analysis()
    
    # Display summary
    reporter = Reporter()
    reporter.display_summary(analysis)
    
    # Save results
    if args.output:
        detector.save_results(args.output)
    
    # Generate HTML report
    if args.report:
        report_file = args.output.replace('.json', '.html') if args.output else 'report.html'
        reporter.generate_html_report(analysis, report_file)
        console.print(f"\n[green]✓ HTML report saved to {report_file}[/green]")
    
    # Return exit code based on findings
    discrepancy_count = analysis.get('packages_with_discrepancies', 0)
    if discrepancy_count > 0:
        console.print(f"\n[bold red]Found discrepancies in {discrepancy_count} packages![/bold red]")
        sys.exit(1)
    else:
        console.print(f"\n[bold green]No discrepancies found.[/bold green]")
        sys.exit(0)


if __name__ == "__main__":
    main()

