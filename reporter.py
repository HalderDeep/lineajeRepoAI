"""
Reporting and visualization tools
"""
import json
from typing import Dict, Any, List
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


class Reporter:
    """Generate reports and visualizations for discrepancy analysis"""
    
    def display_summary(self, analysis: Dict[str, Any]):
        """Display a summary table of the analysis"""
        if not analysis:
            return
        
        # Summary statistics
        summary_table = Table(title="Analysis Summary", show_header=True, header_style="bold magenta")
        summary_table.add_column("Metric", style="cyan")
        summary_table.add_column("Value", style="white")
        
        summary_table.add_row("Total Packages Analyzed", str(analysis.get('total_packages', 0)))
        summary_table.add_row("Packages with Discrepancies", str(analysis.get('packages_with_discrepancies', 0)))
        
        if 'summary' in analysis:
            summary_data = analysis['summary']
            
            # By type
            if 'by_type' in summary_data:
                for issue_type, count in summary_data['by_type'].items():
                    summary_table.add_row(f"  {issue_type}", str(count))
            
            # By severity
            if 'by_severity' in summary_data:
                summary_table.add_row("", "")  # Empty row for spacing
                for severity, count in summary_data['by_severity'].items():
                    color = {
                        'critical': 'red',
                        'high': 'red',
                        'medium': 'yellow',
                        'low': 'blue'
                    }.get(severity, 'white')
                    summary_table.add_row(f"  Severity: {severity.upper()}", f"[{color}]{count}[/{color}]")
        
        console.print("\n")
        console.print(summary_table)
        console.print("\n")
        
        # Detailed discrepancies table
        if 'discrepancies' in analysis and analysis['discrepancies']:
            self._display_discrepancies_table(analysis['discrepancies'])
    
    def _display_discrepancies_table(self, discrepancies: List[Dict[str, Any]]):
        """Display detailed discrepancies table"""
        table = Table(title="Detailed Discrepancies", show_header=True, header_style="bold red")
        table.add_column("Package", style="cyan", width=20)
        table.add_column("Ecosystem", style="blue", width=10)
        table.add_column("Issue Type", style="yellow", width=25)
        table.add_column("Severity", style="white", width=10)
        table.add_column("Details", style="white", width=40)
        
        for disc in discrepancies:
            package = disc.get('package', 'Unknown')
            ecosystem = disc.get('ecosystem', 'Unknown')
            
            for issue in disc.get('discrepancies', []):
                severity = issue.get('severity', 'unknown')
                severity_color = {
                    'critical': 'red',
                    'high': 'red',
                    'medium': 'yellow',
                    'low': 'blue'
                }.get(severity, 'white')
                
                table.add_row(
                    package,
                    ecosystem,
                    issue.get('type', 'Unknown'),
                    f"[{severity_color}]{severity.upper()}[/{severity_color}]",
                    issue.get('description', 'N/A')[:40]
                )
        
        console.print(table)
        console.print("\n")
    
    def generate_html_report(self, analysis: Dict[str, Any], filename: str = "report.html"):
        """Generate an HTML report"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Package Discrepancy Report</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }}
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
        }}
        .header p {{
            margin: 10px 0 0 0;
            opacity: 0.9;
        }}
        .summary {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }}
        .summary h2 {{
            margin-top: 0;
            color: #667eea;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .stat-card {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }}
        .stat-card h3 {{
            margin: 0;
            font-size: 2em;
            color: #667eea;
        }}
        .stat-card p {{
            margin: 5px 0 0 0;
            color: #666;
        }}
        .discrepancy {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            border-left: 4px solid #e74c3c;
        }}
        .discrepancy h3 {{
            margin-top: 0;
            color: #e74c3c;
        }}
        .issue {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }}
        .severity {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: bold;
        }}
        .severity-critical {{
            background: #e74c3c;
            color: white;
        }}
        .severity-high {{
            background: #e67e22;
            color: white;
        }}
        .severity-medium {{
            background: #f39c12;
            color: white;
        }}
        .severity-low {{
            background: #3498db;
            color: white;
        }}
        .ai-analysis {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-top: 30px;
            border-left: 4px solid #9b59b6;
        }}
        .ai-analysis h2 {{
            margin-top: 0;
            color: #9b59b6;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            color: #666;
            font-size: 0.9em;
        }}
        pre {{
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🔍 Package Discrepancy Report</h1>
        <p>AI-Powered Analysis of gold.lineaje.com vs deps.dev</p>
        <p>Generated: {timestamp}</p>
    </div>
    
    <div class="summary">
        <h2>Summary</h2>
        <div class="stats">
            <div class="stat-card">
                <h3>{analysis.get('total_packages', 0)}</h3>
                <p>Total Packages Analyzed</p>
            </div>
            <div class="stat-card">
                <h3>{analysis.get('packages_with_discrepancies', 0)}</h3>
                <p>Packages with Discrepancies</p>
            </div>
"""
        
        if 'summary' in analysis and 'by_severity' in analysis['summary']:
            for severity, count in analysis['summary']['by_severity'].items():
                html += f"""
            <div class="stat-card">
                <h3>{count}</h3>
                <p>{severity.upper()} Severity Issues</p>
            </div>
"""
        
        html += """
        </div>
    </div>
"""
        
        # Add discrepancies
        if 'discrepancies' in analysis and analysis['discrepancies']:
            html += """
    <h2 style="color: #e74c3c; margin-top: 40px;">⚠️ Discrepancies Found</h2>
"""
            
            for disc in analysis['discrepancies']:
                package = disc.get('package', 'Unknown')
                ecosystem = disc.get('ecosystem', 'Unknown')
                
                html += f"""
    <div class="discrepancy">
        <h3>{ecosystem}/{package}</h3>
"""
                
                for issue in disc.get('discrepancies', []):
                    severity = issue.get('severity', 'unknown')
                    html += f"""
        <div class="issue">
            <span class="severity severity-{severity}">{severity.upper()}</span>
            <strong>{issue.get('type', 'Unknown').replace('_', ' ').title()}</strong>
            <p>{issue.get('description', 'N/A')}</p>
        </div>
"""
                
                html += """
    </div>
"""
        
        # Add AI analysis
        if 'ai_analysis' in analysis:
            html += f"""
    <div class="ai-analysis">
        <h2>🤖 AI Analysis & Insights</h2>
        <div style="white-space: pre-wrap;">{analysis['ai_analysis']}</div>
    </div>
"""
        
        html += """
    <div class="footer">
        <p>Generated by AI-Powered Package Discrepancy Detector</p>
        <p>For Lineaje Technical Assignment</p>
    </div>
</body>
</html>
"""
        
        with open(filename, 'w') as f:
            f.write(html)
        
        console.print(f"[green]✓ HTML report generated: {filename}[/green]")
    
    def generate_json_report(self, analysis: Dict[str, Any], filename: str = "report.json"):
        """Generate a JSON report"""
        with open(filename, 'w') as f:
            json.dump(analysis, f, indent=2, default=str)
        
        console.print(f"[green]✓ JSON report generated: {filename}[/green]")

