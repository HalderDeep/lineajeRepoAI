"""
AI-powered analyzer for detecting and explaining package discrepancies
"""
import os
import json
from typing import Dict, List, Any, Optional
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

console = Console()

try:
    from anthropic import Anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False

try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False


class AIAnalyzer:
    """Uses AI to analyze package discrepancies and provide insights"""
    
    def __init__(self, provider: str = "anthropic"):
        """
        Initialize AI analyzer
        
        Args:
            provider: AI provider to use ('anthropic' or 'openai')
        """
        self.provider = provider.lower()
        
        if self.provider == "anthropic" and HAS_ANTHROPIC:
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if api_key:
                self.client = Anthropic(api_key=api_key)
            else:
                console.print("[yellow]Warning: ANTHROPIC_API_KEY not set[/yellow]")
                self.client = None
        elif self.provider == "openai" and HAS_OPENAI:
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                openai.api_key = api_key
                self.client = openai
            else:
                console.print("[yellow]Warning: OPENAI_API_KEY not set[/yellow]")
                self.client = None
        else:
            console.print(f"[yellow]Warning: {provider} not available or API key not set[/yellow]")
            self.client = None
    
    def analyze_discrepancies(self, comparisons: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze multiple package comparisons and identify patterns
        
        Args:
            comparisons: List of comparison dictionaries
            
        Returns:
            Analysis results with AI insights
        """
        if not self.client:
            return self._fallback_analysis(comparisons)
        
        # Filter to only discrepancies
        discrepancies = [c for c in comparisons if c.get('has_discrepancies')]
        
        if not discrepancies:
            return {
                'total_packages': len(comparisons),
                'packages_with_discrepancies': 0,
                'analysis': 'No discrepancies found in the analyzed packages.',
                'recommendations': []
            }
        
        # Prepare data for AI analysis
        summary_data = self._prepare_summary(discrepancies)
        
        # Get AI analysis
        ai_analysis = self._get_ai_analysis(summary_data)
        
        return {
            'total_packages': len(comparisons),
            'packages_with_discrepancies': len(discrepancies),
            'discrepancies': discrepancies,
            'ai_analysis': ai_analysis,
            'summary': summary_data
        }
    
    def _prepare_summary(self, discrepancies: List[Dict]) -> Dict[str, Any]:
        """Prepare a summary of discrepancies for AI analysis"""
        summary = {
            'total_discrepancies': len(discrepancies),
            'by_type': {},
            'by_severity': {},
            'packages': []
        }
        
        for disc in discrepancies:
            pkg_summary = {
                'package': disc.get('package'),
                'ecosystem': disc.get('ecosystem'),
                'issues': []
            }
            
            for issue in disc.get('discrepancies', []):
                issue_type = issue.get('type')
                severity = issue.get('severity', 'unknown')
                
                # Count by type
                summary['by_type'][issue_type] = summary['by_type'].get(issue_type, 0) + 1
                
                # Count by severity
                summary['by_severity'][severity] = summary['by_severity'].get(severity, 0) + 1
                
                pkg_summary['issues'].append({
                    'type': issue_type,
                    'severity': severity,
                    'description': issue.get('description')
                })
            
            summary['packages'].append(pkg_summary)
        
        return summary
    
    def _get_ai_analysis(self, summary_data: Dict) -> str:
        """Get AI-powered analysis of the discrepancies"""
        prompt = f"""You are analyzing discrepancies between two package vulnerability databases:
1. gold.lineaje.com (Lineaje's service)
2. deps.dev (Google's Open Source Insights)

Here's a summary of the discrepancies found:

{json.dumps(summary_data, indent=2)}

Please provide:
1. A clear analysis of what these discrepancies mean
2. Which discrepancies are most critical and why
3. Potential root causes for these discrepancies
4. Recommendations for package maintainers and security teams
5. Risk assessment for users relying on the Lineaje data

Be specific and actionable. Focus on security implications."""

        try:
            if self.provider == "anthropic":
                response = self.client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=2000,
                    messages=[{
                        "role": "user",
                        "content": prompt
                    }]
                )
                return response.content[0].text
            
            elif self.provider == "openai":
                response = self.client.ChatCompletion.create(
                    model="gpt-4",
                    messages=[{
                        "role": "user",
                        "content": prompt
                    }],
                    max_tokens=2000
                )
                return response.choices[0].message.content
            
        except Exception as e:
            console.print(f"[red]Error getting AI analysis: {str(e)}[/red]")
            return self._fallback_analysis_text(summary_data)
    
    def _fallback_analysis(self, comparisons: List[Dict]) -> Dict[str, Any]:
        """Fallback analysis when AI is not available"""
        discrepancies = [c for c in comparisons if c.get('has_discrepancies')]
        summary = self._prepare_summary(discrepancies)
        
        return {
            'total_packages': len(comparisons),
            'packages_with_discrepancies': len(discrepancies),
            'discrepancies': discrepancies,
            'ai_analysis': self._fallback_analysis_text(summary),
            'summary': summary
        }
    
    def _fallback_analysis_text(self, summary: Dict) -> str:
        """Generate basic analysis text without AI"""
        text = f"""
## Discrepancy Analysis

**Total Packages with Discrepancies:** {summary['total_discrepancies']}

### Issues by Type:
"""
        for issue_type, count in summary['by_type'].items():
            text += f"- {issue_type}: {count} packages\n"
        
        text += "\n### Severity Breakdown:\n"
        for severity, count in summary['by_severity'].items():
            text += f"- {severity.upper()}: {count} issues\n"
        
        text += """
### Critical Findings:
These discrepancies suggest potential data synchronization issues between Lineaje 
and deps.dev. Security teams should verify package information from multiple sources 
before making security decisions.
"""
        return text
    
    def smart_package_selection(self, ecosystem: str = "npm", count: int = 10) -> List[Dict[str, str]]:
        """
        Use AI to intelligently select packages that are likely to have discrepancies
        
        Args:
            ecosystem: Package ecosystem to focus on
            count: Number of packages to suggest
            
        Returns:
            List of package suggestions
        """
        prompt = f"""Suggest {count} popular {ecosystem} packages that are likely to have 
discrepancies between different vulnerability databases. Focus on:
1. Packages with complex dependency trees
2. Packages with known security issues
3. Popular packages that are frequently updated

Return ONLY a JSON array of objects with 'name' and 'reason' fields.
Example: [{{"name": "lodash", "reason": "Complex dependencies and frequent updates"}}]"""

        try:
            if self.provider == "anthropic" and self.client:
                response = self.client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=1000,
                    messages=[{"role": "user", "content": prompt}]
                )
                
                # Extract JSON from response
                text = response.content[0].text
                # Find JSON array in the response
                start = text.find('[')
                end = text.rfind(']') + 1
                if start >= 0 and end > start:
                    return json.loads(text[start:end])
            
            elif self.provider == "openai" and self.client:
                response = self.client.ChatCompletion.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=1000
                )
                text = response.choices[0].message.content
                start = text.find('[')
                end = text.rfind(']') + 1
                if start >= 0 and end > start:
                    return json.loads(text[start:end])
        
        except Exception as e:
            console.print(f"[yellow]Could not get AI suggestions: {str(e)}[/yellow]")
        
        # Fallback to hardcoded popular packages
        return self._get_fallback_packages(ecosystem, count)
    
    def _get_fallback_packages(self, ecosystem: str, count: int) -> List[Dict[str, str]]:
        """Fallback package list when AI is not available"""
        packages = {
            'npm': [
                {'name': 'lodash', 'reason': 'Extremely popular utility library'},
                {'name': 'axios', 'reason': 'Popular HTTP client with dependencies'},
                {'name': 'express', 'reason': 'Major web framework'},
                {'name': 'react', 'reason': 'Complex dependency tree'},
                {'name': 'moment', 'reason': 'Deprecated with known issues'},
                {'name': 'webpack', 'reason': 'Many dependencies'},
                {'name': 'eslint', 'reason': 'Plugin ecosystem'},
                {'name': 'chalk', 'reason': 'Simple but popular'},
                {'name': 'commander', 'reason': 'CLI framework'},
                {'name': 'debug', 'reason': 'Widely used utility'},
            ],
            'pypi': [
                {'name': 'requests', 'reason': 'Most popular HTTP library'},
                {'name': 'numpy', 'reason': 'Scientific computing base'},
                {'name': 'django', 'reason': 'Major web framework'},
                {'name': 'flask', 'reason': 'Micro web framework'},
                {'name': 'pytest', 'reason': 'Testing framework'},
                {'name': 'boto3', 'reason': 'AWS SDK with many dependencies'},
                {'name': 'pandas', 'reason': 'Data analysis library'},
                {'name': 'sqlalchemy', 'reason': 'ORM with complex deps'},
                {'name': 'click', 'reason': 'CLI framework'},
                {'name': 'pyyaml', 'reason': 'Known vulnerabilities'},
            ]
        }
        
        return packages.get(ecosystem.lower(), packages['npm'])[:count]

