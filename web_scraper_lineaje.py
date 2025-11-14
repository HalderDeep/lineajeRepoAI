"""
Web scraper for gold.lineaje.com using Playwright
Since Lineaje doesn't have a public API, we scrape the web interface
"""
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import time
from typing import Dict, List, Optional, Any
from rich.console import Console

console = Console()


class LineajeWebScraper:
    """Scrapes package data from gold.lineaje.com web interface"""
    
    BASE_URL = "https://gold.lineaje.com"
    
    def __init__(self, headless: bool = True):
        """
        Initialize web scraper
        
        Args:
            headless: Run browser in headless mode (default True)
        """
        self.playwright = None
        self.browser = None
        self.page = None
        self.headless = headless
    
    def __enter__(self):
        """Context manager entry"""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)
        self.page = self.browser.new_page()
        # Set a reasonable viewport
        self.page.set_viewport_size({"width": 1280, "height": 720})
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        if self.page:
            self.page.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
    
    def get_package_info(self, ecosystem: str, package_name: str) -> Optional[Dict[str, Any]]:
        """
        Scrape package information from Lineaje web interface
        
        Args:
            ecosystem: Package ecosystem (npm, pypi, maven, etc.)
            package_name: Name of the package
            
        Returns:
            Dictionary with package info or None if not found
        """
        try:
            console.print(f"[cyan]🌐 Web scraping Lineaje for {ecosystem}/{package_name}...[/cyan]")
            
            # Direct navigation to package details page
            # URL pattern: https://gold.lineaje.com/package-details/{ecosystem}/{package_name}
            package_url = f"{self.BASE_URL}/package-details/{ecosystem.lower()}/{package_name}"
            
            console.print(f"[cyan]Navigating to: {package_url}[/cyan]")
            
            # Navigate directly to package details page
            try:
                self.page.goto(package_url, wait_until="domcontentloaded", timeout=20000)
                # Wait longer for dynamic content to load (Lineaje loads data dynamically)
                time.sleep(5)
                package_found = True
                console.print(f"[green]✓ Loaded package details page[/green]")
            except Exception as e:
                console.print(f"[red]Failed to load package page: {str(e)}[/red]")
                return None
            
            # Now we're on the package details page
            # Extract vulnerability data from the version table
            vulnerability_count = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0, 'exploitable': 0}
            total_critical = 0
            
            try:
                # Wait a bit more for dynamic content
                time.sleep(2)
                
                # Look for vulnerability data in the table
                # The format is like "E 0 C 1 H 3" (Exploitable, Critical, High)
                page_content = self.page.content()
                
                import re
                
                # Method 1: Extract from page content using regex
                # Find all occurrences of vulnerability patterns like "E 0 C 1 H 3"
                vuln_patterns = re.findall(r'E\s+(\d+)\s+C\s+(\d+)\s+H\s+(\d+)', page_content)
                
                if vuln_patterns:
                    console.print(f"[cyan]Found {len(vuln_patterns)} vulnerability patterns[/cyan]")
                    
                    # Use the FIRST vulnerability pattern (as user suggested)
                    if len(vuln_patterns) > 0:
                        exploitable, critical, high = vuln_patterns[0]
                        vulnerability_count['exploitable'] = int(exploitable)
                        vulnerability_count['critical'] = int(critical)
                        vulnerability_count['high'] = int(high)
                        
                        console.print(f"[cyan]First version: E={exploitable}, C={critical}, H={high}[/cyan]")
                    
                    # Also check for maximum across all versions for comparison
                    max_c = max_h = 0
                    for e, c, h in vuln_patterns:
                        max_c = max(max_c, int(c))
                        max_h = max(max_h, int(h))
                    
                    # Use the higher values if they exist
                    if max_c > vulnerability_count['critical'] or max_h > vulnerability_count['high']:
                        vulnerability_count['critical'] = max_c
                        vulnerability_count['high'] = max_h
                        console.print(f"[cyan]Using max across versions: C={max_c}, H={max_h}[/cyan]")
                else:
                    console.print(f"[yellow]No vulnerability patterns found in page content[/yellow]")
                
                # Method 2: Try extracting from table rows directly
                try:
                    # Get the first data row from the version table
                    tables = self.page.locator("table").all()
                    
                    if len(tables) > 0:
                        # Get the first table (version list)
                        table = tables[0]
                        rows = table.locator("tr").all()
                        
                        # Look through rows for vulnerability data
                        for idx, row in enumerate(rows):
                            try:
                                text = row.inner_text()
                                
                                # Skip header row
                                if 'Version' in text and 'Vulnerabilities' in text:
                                    continue
                                
                                # Look for pattern "E X C Y H Z"
                                if 'E ' in text and 'C ' in text and 'H ' in text:
                                    # Parse the vulnerability counts
                                    parts = text.split()
                                    temp_e = temp_c = temp_h = 0
                                    
                                    for i, part in enumerate(parts):
                                        try:
                                            if part == 'E' and i+1 < len(parts) and parts[i+1].isdigit():
                                                temp_e = int(parts[i+1])
                                                vulnerability_count['exploitable'] = max(vulnerability_count['exploitable'], temp_e)
                                            elif part == 'C' and i+1 < len(parts) and parts[i+1].isdigit():
                                                temp_c = int(parts[i+1])
                                                vulnerability_count['critical'] = max(vulnerability_count['critical'], temp_c)
                                            elif part == 'H' and i+1 < len(parts) and parts[i+1].isdigit():
                                                temp_h = int(parts[i+1])
                                                vulnerability_count['high'] = max(vulnerability_count['high'], temp_h)
                                        except (ValueError, IndexError):
                                            continue
                                    
                                    # Found first row with vulnerability data
                                    if temp_c > 0 or temp_h > 0 or temp_e > 0:
                                        console.print(f"[cyan]Extracted from table row {idx}: E={temp_e}, C={temp_c}, H={temp_h}[/cyan]")
                                        # Break after finding first version with vulnerabilities
                                        break
                            except:
                                continue
                except Exception as e:
                    console.print(f"[yellow]Table row extraction failed: {str(e)}[/yellow]")
                
                # Only try Vulnerabilities tab if we haven't found data yet
                if vulnerability_count['critical'] == 0 and vulnerability_count['high'] == 0:
                    # Method 3: Click Vulnerabilities tab and get summary
                    try:
                        vuln_tab = self.page.get_by_role("tab", name="Vulnerabilities")
                        if vuln_tab.is_visible(timeout=2000):
                            vuln_tab.click()
                            time.sleep(2)
                            
                            # Look for vulnerability summary
                            vuln_content = self.page.content()
                            
                            # Try to find patterns like "Exploitable: 0", "Critical: 1", etc.
                            import re
                            
                            exploitable_match = re.search(r'Exploitable:\s*(\d+)', vuln_content)
                            critical_match = re.search(r'Critical:\s*(\d+)', vuln_content)
                            high_match = re.search(r'High:\s*(\d+)', vuln_content)
                            
                            if exploitable_match:
                                vulnerability_count['exploitable'] = max(vulnerability_count['exploitable'], int(exploitable_match.group(1)))
                            if critical_match:
                                vulnerability_count['critical'] = max(vulnerability_count['critical'], int(critical_match.group(1)))
                            if high_match:
                                vulnerability_count['high'] = max(vulnerability_count['high'], int(high_match.group(1)))
                    except Exception as e:
                        console.print(f"[yellow]Vulnerabilities tab method failed: {str(e)}[/yellow]")
                
            except Exception as e:
                console.print(f"[yellow]Could not extract full vulnerability details: {str(e)}[/yellow]")
            
            # Calculate total critical vulnerabilities (Critical + High)
            total_critical = vulnerability_count.get('critical', 0) + vulnerability_count.get('high', 0)
            
            console.print(f"[cyan]Final counts: E={vulnerability_count['exploitable']}, C={vulnerability_count['critical']}, H={vulnerability_count['high']}[/cyan]")
            
            if total_critical > 0:
                console.print(f"[green]✓ Found {total_critical} critical/high vulnerabilities from Lineaje[/green]")
            else:
                console.print(f"[yellow]⚠ Lineaje shows 0 critical/high vulnerabilities[/yellow]")
            
            return {
                'source': 'lineaje',
                'ecosystem': ecosystem,
                'package': package_name,
                'url': self.page.url,
                'raw_data': vulnerability_count,
                'dependencies_count': 1,  # Simplified - Lineaje shows this differently
                'vulnerabilities': [],  # Could be populated with details if needed
                'critical_vulns_count': total_critical,
                'vulnerability_breakdown': vulnerability_count
            }
            
        except PlaywrightTimeout as e:
            console.print(f"[red]Timeout while scraping Lineaje: {str(e)}[/red]")
            return None
        except Exception as e:
            console.print(f"[red]Error scraping Lineaje: {str(e)}[/red]")
            import traceback
            traceback.print_exc()
            return None


# Example usage and testing
if __name__ == "__main__":
    print("Testing Lineaje Web Scraper...")
    print("="*50)
    
    test_packages = [
        ('npm', 'lodash'),
        ('npm', 'axios'),
    ]
    
    for ecosystem, package in test_packages:
        print(f"\nTesting: {ecosystem}/{package}")
        try:
            with LineajeWebScraper(headless=True) as scraper:
                result = scraper.get_package_info(ecosystem, package)
                if result:
                    print(f"✓ Success!")
                    print(f"  Critical/High vulns: {result['critical_vulns_count']}")
                    print(f"  Breakdown: {result['vulnerability_breakdown']}")
                else:
                    print("✗ Failed to get data")
        except Exception as e:
            print(f"✗ Error: {str(e)}")

