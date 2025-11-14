"""
Data fetchers for gold.lineaje.com and deps.dev
"""
import requests
import time
from typing import Dict, List, Optional, Any
from rich.console import Console

console = Console()

# Flag to use web scraper for Lineaje (set to True to use Playwright scraper)
USE_WEB_SCRAPER = True

try:
    from web_scraper_lineaje import LineajeWebScraper
    HAS_WEB_SCRAPER = True
except ImportError:
    HAS_WEB_SCRAPER = False
    console.print("[yellow]Note: Playwright web scraper not available. Install with: pip install playwright && python -m playwright install chromium[/yellow]")


class LineajeFetcher:
    """Fetches package data from gold.lineaje.com"""
    
    BASE_URL = "https://gold.lineaje.com"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
    
    def get_package_info(self, ecosystem: str, package_name: str, use_web_scraper: bool = USE_WEB_SCRAPER) -> Optional[Dict[str, Any]]:
        """
        Fetch package information from Lineaje
        
        Args:
            ecosystem: Package ecosystem (npm, pypi, maven, etc.)
            package_name: Name of the package
            use_web_scraper: If True and available, use Playwright to scrape the website
            
        Returns:
            Dictionary with package info or None if not found
        """
        # Use web scraper if available and enabled
        if use_web_scraper and HAS_WEB_SCRAPER:
            try:
                with LineajeWebScraper(headless=True) as scraper:
                    return scraper.get_package_info(ecosystem, package_name)
            except Exception as e:
                console.print(f"[yellow]Web scraper failed, falling back to API: {str(e)}[/yellow]")
                # Fall through to API attempt below
        
        # Fallback to API attempt (will likely fail as there's no public API)
        try:
            # Try multiple URL patterns that gold.lineaje.com might use
            urls_to_try = [
                f"{self.BASE_URL}/api/v1/packages/{ecosystem}/{package_name}",
                f"{self.BASE_URL}/package/{ecosystem}/{package_name}",
                f"{self.BASE_URL}/{ecosystem}/{package_name}",
            ]
            
            for url in urls_to_try:
                console.print(f"[cyan]Trying Lineaje URL: {url}[/cyan]")
                response = self.session.get(url, timeout=10)
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        return {
                            'source': 'lineaje',
                            'ecosystem': ecosystem,
                            'package': package_name,
                            'url': url,
                            'raw_data': data,
                            'dependencies_count': self._extract_dep_count(data),
                            'vulnerabilities': self._extract_vulns(data),
                            'critical_vulns_count': self._count_critical_vulns(data)
                        }
                    except ValueError:
                        # Not JSON, might be HTML
                        return {
                            'source': 'lineaje',
                            'ecosystem': ecosystem,
                            'package': package_name,
                            'url': url,
                            'raw_data': {'html': response.text[:500]},
                            'dependencies_count': 0,
                            'vulnerabilities': [],
                            'critical_vulns_count': 0,
                            'note': 'HTML response received'
                        }
            
            console.print(f"[yellow]No successful response from Lineaje for {package_name}[/yellow]")
            return None
            
        except Exception as e:
            console.print(f"[red]Error fetching from Lineaje: {str(e)}[/red]")
            return None
    
    def _extract_dep_count(self, data: Dict) -> int:
        """Extract dependency count from Lineaje data"""
        # Try various possible field names
        if isinstance(data, dict):
            for key in ['dependencies', 'deps', 'dependency_count', 'dep_count']:
                if key in data:
                    val = data[key]
                    if isinstance(val, list):
                        return len(val)
                    elif isinstance(val, int):
                        return val
        return 0
    
    def _extract_vulns(self, data: Dict) -> List[Dict]:
        """Extract vulnerabilities from Lineaje data"""
        if isinstance(data, dict):
            for key in ['vulnerabilities', 'vulns', 'security', 'cves']:
                if key in data and isinstance(data[key], list):
                    return data[key]
        return []
    
    def _count_critical_vulns(self, data: Dict) -> int:
        """Count critical vulnerabilities"""
        vulns = self._extract_vulns(data)
        critical_count = 0
        for vuln in vulns:
            if isinstance(vuln, dict):
                severity = vuln.get('severity', '').upper()
                if severity in ['CRITICAL', 'HIGH']:
                    critical_count += 1
        return critical_count


class DepsDevFetcher:
    """Fetches package data from deps.dev (Google's Open Source Insights)"""
    
    BASE_URL = "https://api.deps.dev/v3alpha"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
    
    def get_package_info(self, ecosystem: str, package_name: str, version: str = "") -> Optional[Dict[str, Any]]:
        """
        Fetch package information from deps.dev
        
        Args:
            ecosystem: Package ecosystem (npm, pypi, maven, etc.)
            package_name: Name of the package
            version: Optional version (if not provided, gets latest)
            
        Returns:
            Dictionary with package info or None if not found
        """
        try:
            # Map ecosystem names to deps.dev format
            ecosystem_map = {
                'npm': 'npm',
                'pypi': 'pypi',
                'maven': 'maven',
                'cargo': 'cargo',
                'go': 'go'
            }
            
            deps_ecosystem = ecosystem_map.get(ecosystem.lower(), ecosystem.lower())
            
            # First, get the package info to find latest version if needed
            if not version:
                pkg_url = f"{self.BASE_URL}/systems/{deps_ecosystem}/packages/{package_name}"
                console.print(f"[cyan]Fetching from deps.dev: {pkg_url}[/cyan]")
                response = self.session.get(pkg_url, timeout=10)
                
                if response.status_code == 200:
                    pkg_data = response.json()
                    # Get latest version
                    versions = pkg_data.get('versions', [])
                    if versions:
                        version = versions[-1].get('versionKey', {}).get('version', '')
            
            if not version:
                console.print(f"[yellow]Could not determine version for {package_name}[/yellow]")
                return None
            
            # Get detailed version info with dependencies
            version_url = f"{self.BASE_URL}/systems/{deps_ecosystem}/packages/{package_name}/versions/{version}"
            console.print(f"[cyan]Fetching version details: {version_url}[/cyan]")
            response = self.session.get(version_url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Get dependencies
                deps = self._extract_dependencies(data)
                
                # Get advisories (vulnerabilities)
                advisories = data.get('advisoryKeys', [])
                
                return {
                    'source': 'deps.dev',
                    'ecosystem': ecosystem,
                    'package': package_name,
                    'version': version,
                    'url': version_url,
                    'raw_data': data,
                    'dependencies': deps,
                    'dependencies_count': len(deps),
                    'vulnerabilities': advisories,
                    'critical_vulns_count': len(advisories),  # Simplified - could enhance
                    'links': data.get('links', [])
                }
            else:
                console.print(f"[yellow]deps.dev returned status {response.status_code}[/yellow]")
                return None
                
        except Exception as e:
            console.print(f"[red]Error fetching from deps.dev: {str(e)}[/red]")
            return None
    
    def _extract_dependencies(self, data: Dict) -> List[Dict]:
        """Extract dependencies from deps.dev data"""
        dependencies = []
        
        # deps.dev provides dependency groups
        dep_groups = data.get('dependencyGroups', [])
        for group in dep_groups:
            deps_list = group.get('dependencies', [])
            for dep in deps_list:
                dependencies.append({
                    'name': dep.get('versionKey', {}).get('name', ''),
                    'version': dep.get('versionKey', {}).get('version', ''),
                    'relation': dep.get('relation', '')
                })
        
        return dependencies


def compare_package_data(lineaje_data: Optional[Dict], deps_data: Optional[Dict]) -> Dict[str, Any]:
    """
    Compare data from both sources and identify discrepancies
    
    Args:
        lineaje_data: Data from Lineaje
        deps_data: Data from deps.dev
        
    Returns:
        Dictionary with comparison results and discrepancies
    """
    comparison = {
        'package': None,
        'ecosystem': None,
        'has_discrepancies': False,
        'discrepancies': [],
        'lineaje_data': lineaje_data,
        'deps_data': deps_data
    }
    
    if not lineaje_data or not deps_data:
        comparison['discrepancies'].append({
            'type': 'missing_data',
            'description': 'Data missing from one or both sources'
        })
        comparison['has_discrepancies'] = True
        return comparison
    
    comparison['package'] = lineaje_data.get('package') or deps_data.get('package')
    comparison['ecosystem'] = lineaje_data.get('ecosystem') or deps_data.get('ecosystem')
    
    # Compare dependency counts
    lineaje_deps = lineaje_data.get('dependencies_count', 0)
    deps_dev_deps = deps_data.get('dependencies_count', 0)
    
    if abs(lineaje_deps - deps_dev_deps) > 0:
        comparison['discrepancies'].append({
            'type': 'dependency_count_mismatch',
            'severity': 'high' if abs(lineaje_deps - deps_dev_deps) > 5 else 'medium',
            'lineaje_count': lineaje_deps,
            'deps_dev_count': deps_dev_deps,
            'difference': abs(lineaje_deps - deps_dev_deps),
            'description': f"Dependency count mismatch: Lineaje shows {lineaje_deps}, deps.dev shows {deps_dev_deps}"
        })
        comparison['has_discrepancies'] = True
    
    # Compare vulnerability counts
    lineaje_vulns = lineaje_data.get('critical_vulns_count', 0)
    deps_vulns = deps_data.get('critical_vulns_count', 0)
    
    if abs(lineaje_vulns - deps_vulns) > 0:
        comparison['discrepancies'].append({
            'type': 'vulnerability_count_mismatch',
            'severity': 'critical' if deps_vulns > lineaje_vulns else 'medium',
            'lineaje_count': lineaje_vulns,
            'deps_dev_count': deps_vulns,
            'difference': abs(lineaje_vulns - deps_vulns),
            'description': f"Vulnerability count mismatch: Lineaje shows {lineaje_vulns}, deps.dev shows {deps_vulns}"
        })
        comparison['has_discrepancies'] = True
    
    return comparison

