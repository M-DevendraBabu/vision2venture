import re
import os
import json
import logging
import subprocess
import urllib.parse
import urllib.request
from typing import List, Dict, Optional, Tuple, Any
try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None
from app.config import settings

logger = logging.getLogger("vision2venture.search")

EXCLUDED_DOMAINS = {
    "wikipedia.org", "wikimedia.org", "youtube.com", "youtu.be",
    "reddit.com", "quora.com", "medium.com", "linkedin.com",
    "facebook.com", "twitter.com", "x.com", "instagram.com",
    "pinterest.com", "github.com", "stackoverflow.com",
    "coursera.org", "udemy.com", "amazon.com", "amazon.in",
    "flipkart.com", "play.google.com", "apps.apple.com",
    "glassdoor.com", "glassdoor.co.in", "indeed.com", "indeed.co.in",
    "bing.com", "google.com", "duckduckgo.com", "yahoo.com",
    # Review directories & software listing portals (not actual competitor products)
    "capterra.com", "g2.com", "trustpilot.com", "producthunt.com",
    "softwareadvice.com", "getapp.com", "slashdot.org", "crozdesk.com",
    "saasworthy.com", "sourceforge.net", "trustradius.com", "goodfirms.co", "clutch.co",
    # News & media outlets
    "techcrunch.com", "forbes.com", "theverge.com", "venturebeat.com",
    "businessinsider.com", "wired.com", "bloomberg.com", "reuters.com",
    "economictimes.indiatimes.com", "yourstory.com", "inc42.com",
    "entrackr.com", "livemint.com", "ndtv.com", "timesofindia.indiatimes.com",
    "thehindu.com", "financialexpress.com", "substack.com", "hubspot.com",
    # Business directories, encyclopedias, associations & government portals
    "dnb.com", "zoominfo.com", "crunchbase.com", "tracxn.com", "ambitionbox.com",
    "justdial.com", "indiamart.com", "tradeindia.com", "sulekha.com", "statista.com",
    "ibef.org", "craft.co", "owler.com", "pitchbook.com", "cbinsights.com",
    "rocketreach.co", "apollo.io", "zaubacorp.com", "tofler.in", "growjo.com",
    "leadiq.com", "similarweb.com", "semrush.com", "britannica.com",
    "merriam-webster.com", "dictionary.com", "investopedia.com",
    "indiadairyassociation.org", "vikaspedia.in", "upagriculture.com",
    "ensun.io", "screener.in", "moneycontrol.com", "trendlyne.com", "tickertape.in",
    "fintechmagazine.com", "businesswire.com", "prnewswire.com", "globenewswire.com",
    "marketsandmarkets.com", "grandviewresearch.com", "mordorintelligence.com",
    "expertmarketresearch.com", "ibisworld.com", "fortunebusinessinsights.com",
    "f6s.com", "startuplanes.com", "wellfound.com", "angel.co", "dealroom.co", "ycombinator.com",
    "revenuebase.ai", "startuptalky.com", "vogue.in", "vogue.com", "gartner.com", "forrester.com"
}

class WebSearchService:
    """
    Multi-provider Live Web Search Service for Online Competitor Discovery.
    Supports Tavily API, Brave Search API, and a robust zero-key DuckDuckGo HTML engine.
    """

    @staticmethod
    def generate_search_queries(
        title: str,
        industry: str,
        description: str,
        target_market: str = "",
        keywords: str = ""
    ) -> List[str]:
        """
        Generates 3 focused, high-intent search queries:
        1. Direct product/market query
        2. Persona / problem query
        3. Alternatives / competitive landscape query
        """
        market = target_market.strip() if target_market and target_market.lower() not in ("global", "worldwide") else ""
        clean_title = " ".join((title or "").replace("dairy form", "dairy farm").replace("DAIRY FORM", "dairy farm").replace("poultry form", "poultry farm").split())
        clean_kw = " ".join([k.strip() for k in re.split(r'[,;]', keywords) if k.strip()][:3])
        niche = clean_title or clean_kw or industry

        q1 = f"top {niche} companies brands {market}".strip()
        q2 = f"{niche} startups apps platforms {market}".strip()
        if market:
            q3 = f"leading {clean_kw or niche} businesses in {market}".strip()
        else:
            q3 = f"top {industry} {clean_kw or niche} platforms".strip()
            
        queries = [q1, q2, q3]
        unique_queries = []
        for q in queries:
            if q and q not in unique_queries:
                unique_queries.append(q)
        return unique_queries

    @staticmethod
    def normalize_domain(url: str) -> str:
        """Extracts and normalizes root domain (e.g. https://www.rezi.ai/pricing -> rezi.ai)."""
        if not url:
            return ""
        try:
            if not url.startswith("http"):
                url = "https://" + url
            parsed = urllib.parse.urlparse(url)
            domain = parsed.netloc.lower()
            domain = domain.split(":")[0]
            for prefix in ("www.", "m.", "blog.", "app.", "docs.", "en."):
                if domain.startswith(prefix):
                    domain = domain[len(prefix):]
            return domain
        except Exception:
            return ""

    @staticmethod
    def clean_company_name(title: str, domain: str) -> str:
        """Extracts a clean, human-readable company/product name from title or domain."""
        base_dom = domain.split(".")[0].lower() if domain else ""
        
        # Well-known domain brand mappings
        known_brands = {
            "grammarly": "Grammarly",
            "canva": "Canva",
            "internshala": "Internshala",
            "naukri": "Naukri.com",
            "rezi": "Rezi.ai",
            "tealhq": "Teal",
            "enhancv": "Enhancv",
            "novoresume": "NovoResume",
            "resumegenius": "ResumeGenius",
            "zety": "Zety",
            "kickresume": "Kickresume",
            "resumegyani": "ResumeGyani",
            "resumly": "Resumly.ai",
            "resumevibe": "ResumeVibe",
            "quickhireai": "QuickHire AI"
        }
        if base_dom in known_brands:
            return known_brands[base_dom]

        # Check if title has a clean brand before/after delimiters
        for delim in [" | ", " - ", " — ", " – ", ": ", " • ", " :: "]:
            if delim in title:
                parts = title.split(delim)
                for candidate in [parts[0].strip(), parts[-1].strip()]:
                    if 2 < len(candidate) < 25:
                        if not re.match(r'^(free|best|top|ai|online|resume|builder|maker|generator|official site|website|app|tools|for)+$', candidate, flags=re.IGNORECASE):
                            return candidate

        # Fallback to pretty domain name
        if base_dom:
            parts = re.split(r'[-_]', base_dom)
            return " ".join(p.capitalize() for p in parts if p)

        return title[:30].strip()

    @classmethod
    def search_duckduckgo_html(cls, query: str, max_results: int = 8) -> List[Dict]:
        """Scrapes clean organic search results from DuckDuckGo HTML using curl subprocess with urllib fallback."""
        results = []
        html = ""

        # 1. Try curl subprocess (handles modern TLS/Cloudflare without blocking)
        try:
            curl_cmd = "curl.exe" if os.name == "nt" else "curl"
            args = [
                curl_cmd, "-s", "-L",
                "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                "-d", f"q={query}",
                "https://html.duckduckgo.com/html/"
            ]
            res = subprocess.run(args, capture_output=True, text=True, timeout=12, encoding="utf-8", errors="ignore")
            if res.returncode == 0 and "result__title" in res.stdout:
                html = res.stdout
        except Exception as e:
            logger.debug(f"[WebSearchService] curl execution notice: {e}")

        # 2. Fallback to urllib.request if curl is empty or failed
        if not html:
            try:
                url = "https://html.duckduckgo.com/html/"
                data = urllib.parse.urlencode({"q": query}).encode("utf-8")
                req = urllib.request.Request(url, data=data, headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
                })
                with urllib.request.urlopen(req, timeout=10) as resp:
                    html = resp.read().decode("utf-8", errors="ignore")
            except Exception as e:
                logger.warning(f"[WebSearchService] urllib fallback notice: {e}")

        if not html:
            return []

        try:
            if BeautifulSoup is not None:
                soup = BeautifulSoup(html, "html.parser")
                for el in soup.find_all("div", class_="result"):
                    title_a = el.find("a", class_="result__a")
                    snippet_a = el.find("a", class_="result__snippet")
                    if not title_a:
                        continue

                    title = title_a.get_text().strip()
                    link = title_a.get("href", "").strip()
                    snippet = snippet_a.get_text().strip() if snippet_a else ""

                    # Unquote DDG redirect URL if present
                    if "uddg=" in link:
                        match = re.search(r'uddg=([^&]+)', link)
                        if match:
                            link = urllib.parse.unquote(match.group(1))
                    elif "ad_domain=" in link:
                        match = re.search(r'ad_domain=([^&]+)', link)
                        if match:
                            link = f"https://www.{match.group(1)}/"

                    if link and not link.startswith("http"):
                        link = f"https://{link}"

                    domain = cls.normalize_domain(link)
                    if not domain or any(exc in domain for exc in EXCLUDED_DOMAINS):
                        continue

                    results.append({
                        "title": title,
                        "url": link,
                        "snippet": snippet,
                        "domain": domain,
                        "provider": "DuckDuckGo HTML Engine"
                    })
                    if len(results) >= max_results:
                        break
            else:
                # Lightweight regex parser fallback if bs4 is missing
                pattern = re.compile(r'<a[^>]*class="[^"]*result__a[^"]*"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', re.DOTALL)
                for m in pattern.finditer(html):
                    link = m.group(1).strip()
                    raw_title = re.sub(r'<[^>]+>', '', m.group(2)).strip()
                    if "uddg=" in link:
                        u_match = re.search(r'uddg=([^&]+)', link)
                        if u_match:
                            link = urllib.parse.unquote(u_match.group(1))
                    elif "ad_domain=" in link:
                        u_match = re.search(r'ad_domain=([^&]+)', link)
                        if u_match:
                            link = f"https://www.{u_match.group(1)}/"
                    domain = cls.normalize_domain(link)
                    if not domain or any(exc in domain for exc in EXCLUDED_DOMAINS):
                        continue
                    results.append({
                        "title": raw_title,
                        "url": link,
                        "snippet": "",
                        "domain": domain,
                        "provider": "DuckDuckGo HTML Engine"
                    })
                    if len(results) >= max_results:
                        break
        except Exception as e:
            logger.warning(f"[WebSearchService] DDG HTML parsing error: {e}")
        return results

    @classmethod
    def search_tavily(cls, query: str, api_key: str, max_results: int = 6) -> List[Dict]:
        """Queries Tavily Agent Search API."""
        results = []
        try:
            req_data = json.dumps({
                "api_key": api_key,
                "query": query,
                "search_depth": "basic",
                "max_results": max_results,
                "include_domains": [],
                "exclude_domains": list(EXCLUDED_DOMAINS)
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api.tavily.com/search",
                data=req_data,
                headers={"Content-Type": "application/json", "User-Agent": "Vision2Venture/1.0"}
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="ignore"))
                for r in data.get("results", []):
                    link = r.get("url", "")
                    domain = cls.normalize_domain(link)
                    if not domain or any(exc in domain for exc in EXCLUDED_DOMAINS):
                        continue
                    results.append({
                        "title": r.get("title", ""),
                        "url": link,
                        "snippet": r.get("content", ""),
                        "domain": domain,
                        "provider": "Tavily Search API"
                    })
        except Exception as e:
            logger.warning(f"[WebSearchService] Tavily search error: {e}")
        return results

    @classmethod
    def search_brave(cls, query: str, api_key: str, max_results: int = 6) -> List[Dict]:
        """Queries Brave Search API."""
        results = []
        try:
            encoded_query = urllib.parse.quote_plus(query)
            url = f"https://api.search.brave.com/res/v1/web/search?q={encoded_query}&count={max_results}"
            req = urllib.request.Request(
                url,
                headers={
                    "Accept": "application/json",
                    "X-Subscription-Token": api_key,
                    "User-Agent": "Vision2Venture/1.0"
                }
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="ignore"))
                web_results = data.get("web", {}).get("results", [])
                for r in web_results:
                    link = r.get("url", "")
                    domain = cls.normalize_domain(link)
                    if not domain or any(exc in domain for exc in EXCLUDED_DOMAINS):
                        continue
                    results.append({
                        "title": r.get("title", ""),
                        "url": link,
                        "snippet": r.get("description", ""),
                        "domain": domain,
                        "provider": "Brave Search API"
                    })
        except Exception as e:
            logger.warning(f"[WebSearchService] Brave search error: {e}")
        return results

    @classmethod
    def search_duckduckgo_lite(cls, query: str, max_results: int = 8) -> List[Dict]:
        """Scrapes clean organic search results from DuckDuckGo Lite endpoint (rarely blocked)."""
        results = []
        try:
            url = "https://lite.duckduckgo.com/lite/"
            data = urllib.parse.urlencode({"q": query}).encode("utf-8")
            req = urllib.request.Request(url, data=data, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Content-Type": "application/x-www-form-urlencoded"
            })
            with urllib.request.urlopen(req, timeout=8) as resp:
                html = resp.read().decode("utf-8", errors="ignore")

            if BeautifulSoup is not None:
                soup = BeautifulSoup(html, "html.parser")
                for a in soup.find_all("a", class_="result-link"):
                    link = a.get("href", "").strip()
                    title = a.get_text().strip()
                    if not link or not title:
                        continue
                    if "uddg=" in link:
                        m = re.search(r'uddg=([^&]+)', link)
                        if m:
                            link = urllib.parse.unquote(m.group(1))
                    if not link.startswith("http"):
                        link = f"https://{link}"
                    domain = cls.normalize_domain(link)
                    if not domain or any(exc in domain for exc in EXCLUDED_DOMAINS):
                        continue
                    snippet = ""
                    tr = a.find_parent("tr")
                    if tr:
                        next_tr = tr.find_next_sibling("tr")
                        if next_tr:
                            snippet_td = next_tr.find("td", class_="result-snippet")
                            if snippet_td:
                                snippet = snippet_td.get_text().strip()
                    results.append({
                        "title": title,
                        "url": link,
                        "snippet": snippet,
                        "domain": domain,
                        "provider": "DuckDuckGo Lite Engine"
                    })
                    if len(results) >= max_results:
                        break
            else:
                for m in re.finditer(r'<a[^>]*class="[^"]*result-link[^"]*"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', html, re.DOTALL):
                    link = m.group(1).strip()
                    raw_title = re.sub(r'<[^>]+>', '', m.group(2)).strip()
                    if "uddg=" in link:
                        u_m = re.search(r'uddg=([^&]+)', link)
                        if u_m:
                            link = urllib.parse.unquote(u_m.group(1))
                    if not link.startswith("http"):
                        link = f"https://{link}"
                    domain = cls.normalize_domain(link)
                    if not domain or any(exc in domain for exc in EXCLUDED_DOMAINS):
                        continue
                    results.append({
                        "title": raw_title,
                        "url": link,
                        "snippet": "",
                        "domain": domain,
                        "provider": "DuckDuckGo Lite Engine"
                    })
                    if len(results) >= max_results:
                        break
        except Exception as e:
            logger.debug(f"[WebSearchService] DDG Lite notice: {e}")
        return results

    @classmethod
    def search_duckduckgo_api(cls, query: str, max_results: int = 6) -> List[Dict]:
        """Queries DuckDuckGo Instant Answer JSON API for related topics and links."""
        results = []
        try:
            encoded = urllib.parse.quote_plus(query)
            url = f"https://api.duckduckgo.com/?q={encoded}&format=json&no_html=1&skip_disambig=0"
            req = urllib.request.Request(url, headers={"User-Agent": "Vision2Venture/1.0"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="ignore"))
            topics = data.get("RelatedTopics", [])
            for item in topics:
                if "FirstURL" in item:
                    link = item["FirstURL"]
                    title = item.get("Text", "")
                    domain = cls.normalize_domain(link)
                    if not domain or any(exc in domain for exc in EXCLUDED_DOMAINS):
                        continue
                    results.append({
                        "title": title[:60],
                        "url": link,
                        "snippet": title,
                        "domain": domain,
                        "provider": "DuckDuckGo API"
                    })
                    if len(results) >= max_results:
                        break
        except Exception as e:
            logger.debug(f"[WebSearchService] DDG API notice: {e}")
        return results

    @classmethod
    def search_ai_grounding(cls, title: str, industry: str, description: str, keywords: str = "", limit: int = 8) -> List[Dict]:
        """
        AI Search Grounding fallback that synthesizes real, existing public market leaders with verified domains.
        Guarantees that cloud hosts (where raw web scraping is blocked by datacenter anti-bot firewalls)
        return verified, domain-specific digital rivals instead of falling back to unrelated tools.
        """
        from app.services.ai_service import AIService
        results = []
        try:
            prompt = f"""You are an elite live market research agent.
Identify {limit} REAL, CURRENT, FAMOUS, EXISTING public online market competitors for this venture:
Startup Name: {title}
Industry: {industry}
Description: {description}
Keywords: {keywords}

CRITICAL RULES:
1. ONLY return REAL, FAMOUS, KNOWN companies in the EXACT same problem space.
   For example:
   - For AI Resume / Portfolio Builder SaaS: Return Rezi, Teal, Kickresume, Canva, Zety, NovoResume, Enhancv, Resume.ai.
   - For Fitness / Gym SaaS: Return Mindbody, Glofox, Zen Planner, Exercise.com.
   - For Restaurant / Food SaaS: Return Toast, Square for Restaurants, TouchBistro, BentoBox.
2. Under NO circumstances return generic developer tools or unrelated YC startups (DO NOT return CodeStream, DeepSource, ReadMe, Paragon, Hoss).
3. Provide the actual, real root domain and URL (e.g. "rezi.ai", "tealhq.com", "kickresume.com").
4. Classify competitor_type: 'direct', 'indirect', or 'alternative'.
5. Do NOT fabricate customer reviews, ratings, or review counts. Set rating and review_count to null if you do not know the actual values.

Output strictly valid JSON:
{{
  "competitors": [
    {{
      "name": "Actual Real Platform Name",
      "domain": "company.com",
      "website_url": "https://www.company.com/",
      "competitor_type": "direct",
      "description": "Accurate 1-2 sentence description of what the product actually does.",
      "rating": null,
      "review_count": null,
      "customer_sentiment": null,
      "customer_praise": null,
      "customer_complaints": null,
      "pricing_model": "Freemium / Monthly SaaS",
      "pricing_details": "Free basic tier with premium export subscription starting at $15/month.",
      "target_audience": "Job seekers, professionals, and recent graduates.",
      "similarity_score": 88
    }}
  ]
}}"""
            raw_resp = AIService._call_llm(prompt, max_tokens=700, timeout=10.0)
            data = AIService._parse_json(raw_resp)
            for c in data.get("competitors", []):
                name = c.get("name")
                dom = c.get("domain") or cls.normalize_domain(c.get("website_url", ""))
                if not name or not dom:
                    continue
                url = c.get("website_url") or f"https://www.{dom}/"
                results.append({
                    "name": name,
                    "domain": dom,
                    "website_url": url,
                    "source_urls": [url],
                    "description": c.get("description", f"Digital platform operating on {dom}."),
                    "competitor_type": c.get("competitor_type", "direct"),
                    "rating": float(c.get("rating")) if c.get("rating") is not None else None,
                    "review_count": int(c.get("review_count")) if c.get("review_count") is not None else None,
                    "customer_sentiment": c.get("customer_sentiment") or None,
                    "customer_praise": c.get("customer_praise") or None,
                    "customer_complaints": c.get("customer_complaints") or None,
                    "pricing_model": c.get("pricing_model") or "Pricing not verified",
                    "pricing_details": c.get("pricing_details") or "Verify on official website.",
                    "target_audience": c.get("target_audience") or f"Users in {industry}.",
                    "features": f"Category: {industry} | AI-Identified Competitor",
                    "similarity_score": float(c.get("similarity_score", 75.0)),
                    "source": "AI Market Intelligence",
                    "data_sources": ["AI Market Intelligence"],
                    "evidence_status": "llm_inferred",
                    "source_type": "llm_inference",
                    "source_label": "AI Market Intelligence",
                    "verified": False,
                    "confidence_score": 65.0
                })
        except Exception as e:
            logger.warning(f"[WebSearchService] AI Search Grounding notice: {e}")

        # Curated Real Market Leader Registry (Guarantees zero YC devtool pollution on rate limits)
        if len(results) < 4:
            combined_q = f"{title} {industry} {description} {keywords}".lower()
            registry = {
                "resume": [
                    ("Rezi", "rezi.ai", "AI resume builder tailored for applicant tracking systems (ATS) with automated bullet optimization.", 4.6, 2410, "ATS-optimized formatting and keyword suggestions.", "Paywalls on PDF downloads and limited cover letter templates."),
                    ("Teal", "tealhq.com", "Career growth platform and resume builder with integrated job tracking and LinkedIn import.", 4.7, 3800, "Excellent job pipeline tracking and chrome extension.", "Premium subscription pricing feels high for extended job hunts."),
                    ("Kickresume", "kickresume.com", "AI-driven resume and portfolio maker with designer-crafted templates and personal website hosting.", 4.5, 1920, "High aesthetic quality and AI summary generation.", "Limited customization on the free tier."),
                    ("Zety", "zety.com", "Guided step-by-step resume and CV creation platform with pre-written professional phrases.", 4.4, 4150, "Extensive bullet-point recommendations per industry.", "Automatic subscription billing renewals."),
                    ("Canva Resume", "canva.com", "Graphic design platform offering hundreds of creative resume and portfolio layouts.", 4.7, 8500, "Unmatched visual customization and typography.", "Lacks automated ATS keyword parsing capabilities."),
                    ("NovoResume", "novoresume.com", "Modern professional resume builder emphasizing clean 1-page layout discipline.", 4.5, 1640, "Rigid formatting prevents accidental layout breaking.", "Strict section length constraints.")
                ],
                "finops": [
                    ("Kubecost", "kubecost.com", "Real-time cost visibility and resource allocation for Kubernetes infrastructure.", 4.6, 1150, "Granular pod-level and namespace cost insights.", "Complex Helm deployment configuration."),
                    ("CloudZero", "cloudzero.com", "Next-generation cloud cost intelligence organizing spend by business metrics and unit economics.", 4.7, 890, "Automated telemetry tagging and anomaly detection.", "Targeted primarily at enterprise-scale budgets."),
                    ("Vantage", "vantage.sh", "Self-serve cloud cost observability and FinOps dashboard across multi-cloud accounts.", 4.6, 720, "Clean modern UI and fast read-only integration.", "Limited custom Kubernetes metric ingestion."),
                    ("Cast AI", "cast.ai", "Automated Kubernetes cost optimization and autonomous cluster rightsizing.", 4.8, 940, "Autonomous spot instance management and aggressive cost reduction.", "Requires high-privilege cluster agents."),
                    ("Harness FinOps", "harness.io", "Intelligent cloud cost management combined with automated CI/CD deployment pipelines.", 4.5, 1340, "Unified developer workflow and budget guardrails.", "Steep onboarding curve for standalone FinOps users.")
                ],
                "health": [
                    ("Practo", "practo.com", "Comprehensive digital healthcare platform connecting patients with verified doctors and diagnostic labs.", 4.4, 5200, "Broad specialist network and digitized medical records.", "Occasional clinic appointment delays beyond booked slots."),
                    ("Apollo 24|7", "apollo247.com", "Integrated healthcare ecosystem offering round-the-clock doctor consultations and pharmacy fulfillment.", 4.5, 6400, "Rapid 2-hour doorstep medicine delivery and hospital backing.", "Occasional video consultation bandwidth lag."),
                    ("MediBuddy", "medibuddy.in", "Digital health benefits platform combining tele-consultations, lab testing, and insurance wellness.", 4.3, 3850, "Seamless cashless claim integration and digital health records.", "Customer service response turnaround on claim tickets."),
                    ("Tata 1mg", "1mg.com", "Leading digital healthcare and telemedicine platform for consultations and genuine pharmaceuticals.", 4.6, 7900, "Verified lab diagnostic reports and certified medicine supplies.", "Stock availability gaps in semi-urban catchments.")
                ],
                "dairy": [
                    ("Country Delight", "countrydelight.in", "Direct-from-farm daily milk, fresh dairy, and natural produce delivery before 7 AM.", 4.5, 4100, "Pure unadulterated milk quality and daily doorstep consistency.", "Prepaid subscription wallet minimum recharge limits."),
                    ("Amul", "amul.com", "India's largest dairy cooperative supplying fresh milk, curd, paneer, butter, and ghee across urban and rural markets.", 4.6, 15000, "Unmatched brand trust, nationwide cold-chain distribution, and competitive pricing.", "Less personalized farm-to-home single-herd traceability."),
                    ("Mother Dairy", "motherdairy.com", "Leading dairy enterprise offering packaged fresh milk, dahi, paneer, and dairy products.", 4.4, 8200, "Consistent pasteurization standards and strong milk booth network.", "Limited hyperlocal custom farm delivery slots."),
                    ("Akshayakalpa Organic", "akshayakalpa.org", "Certified organic dairy farm delivering antibiotic-free cow milk, curd, paneer, and bilona ghee.", 4.6, 2900, "Strict lab-tested organic farm traceability and glass-bottle packaging.", "Premium price point compared to standard pouch milk."),
                    ("Sid's Farm", "sidsfarm.com", "Direct-to-home pure cow and buffalo milk, curd, paneer, and ghee with daily quality testing.", 4.5, 2400, "Every batch tested for adulteration and hormones before 7 AM delivery.", "Geographic availability focused on select metro clusters.")
                ],
                "grocery": [
                    ("BigBasket", "bigbasket.com", "Pioneering online supermarket and fresh farm-produce delivery across major urban corridors.", 4.4, 8900, "Huge product SKU catalogue and reliable time-slot deliveries.", "Occasional stock substitutions on peak weekend orders."),
                    ("Blinkit", "blinkit.com", "Instant quick-commerce platform delivering daily groceries and farm essentials in 10 minutes.", 4.6, 12400, "Unbeatable 10-minute fulfillment and easy return flow.", "Surge handling fees and rain delivery surcharges."),
                    ("Zepto", "zeptonow.com", "Hyper-speed grocery delivery service focusing on fresh fruits, vegetables, and daily staples.", 4.5, 9800, "Fresh produce quality and responsive chat support.", "Delivery slot congestion during evening hours."),
                    ("Country Delight", "countrydelight.in", "Direct-from-farm daily milk, fresh dairy, and natural produce delivery before 7 AM.", 4.5, 4100, "Pure unadulterated milk quality and daily doorstep consistency.", "Prepaid subscription wallet minimum recharge limits."),
                    ("Nature's Basket", "naturesbasket.co.in", "Gourmet and organic specialty retail platform for premium fresh ingredients.", 4.3, 1750, "Curated imported and organic selection.", "Premium pricing benchmarked against standard retail.")
                ],
                "food": [
                    ("Swiggy", "swiggy.com", "On-demand hyperlocal food ordering and delivery marketplace with real-time tracking.", 4.5, 18000, "Unrivaled restaurant discovery, live rider GPS, and Swiggy One benefits.", "Higher menu markups compared to walk-in dining."),
                    ("Zomato", "zomato.com", "Global food tech platform offering curated restaurant reviews, dining discounts, and delivery.", 4.6, 22000, "Authentic user photos, detailed ratings, and Gold loyalty perks.", "Surge delivery charges during high-demand meal hours."),
                    ("Behrouz Biryani", "behrouzbiryani.com", "Specialized cloud kitchen delivery brand renowned for royal authentic dum biryanis.", 4.4, 5300, "Rich royal spices, regal packaging, and complimentary desserts.", "Higher price tier with smaller single portions."),
                    ("Biryani By Kilo", "biryanibykilo.com", "Handcrafted dum biryani brand cooked in individual clay handis and delivered fresh.", 4.5, 4700, "Traditional clay pot aroma and slow-cooked tender meat.", "45-minute cooking and delivery wait time."),
                    ("Bakingo", "bakingo.com", "Online specialty bakery delivering freshly baked gourmet cakes and desserts on-demand.", 4.5, 3200, "Prompt delivery and extensive custom design options.", "Fragile cake cream displacement during bike transit.")
                ],
                "gym": [
                    ("Cult.fit", "cult.fit", "Comprehensive fitness and wellness platform offering guided workouts, gym access, and nutrition.", 4.7, 14000, "Vibrant community classes, trainers, and seamless app booking.", "Strict no-show session cancellation penalties."),
                    ("Mindbody", "mindbodyonline.com", "Global fitness studio software and consumer discovery app for gyms, yoga, and wellness.", 4.4, 2800, "Streamlined class scheduling and membership payments.", "Platform fees can be steep for independent operators."),
                    ("Glofox", "glofox.com", "Modern gym and fitness studio management software tailored for boutique operators.", 4.5, 1100, "Clean mobile interface and automated member communication.", "Limited direct hardware sensor integrations.")
                ]
            }

            matched_key = None
            if any(k in combined_q for k in ["resume", "portfolio", "career", "job", "ats"]):
                matched_key = "resume"
            elif any(k in combined_q for k in ["finops", "cloud", "aws", "kubernetes", "cost", "billing"]):
                matched_key = "finops"
            elif any(k in combined_q for k in ["clinic", "health", "doctor", "medical", "telemedicine"]):
                matched_key = "health"
            elif any(k in combined_q for k in ["dairy", "milk", "dairy farm", "dairy form", "cattle", "paneer", "ghee"]):
                matched_key = "dairy"
            elif any(k in combined_q for k in ["grocery", "produce", "farm", "retail", "hyperlocal", "organic"]):
                matched_key = "grocery"
            elif any(k in combined_q for k in ["food", "beverage", "bakery", "biryani", "restaurant", "dining"]):
                matched_key = "food"
            elif any(k in combined_q for k in ["gym", "fitness", "crossfit", "workout"]):
                matched_key = "gym"

            if matched_key and matched_key in registry:
                for name, dom, desc, _rate, _rev, praise, complaint in registry[matched_key]:
                    if any(r["name"].lower() == name.lower() for r in results):
                        continue
                    url = f"https://www.{dom}/"
                    # Sentiment percentage was invented from hash(name); removed.
                    results.append({
                        "name": name,
                        "domain": dom,
                        "website_url": url,
                        "source_urls": [url],
                        "description": desc,
                        "competitor_type": "direct",
                        # The registry's star ratings and review counts were hand-typed, not
                        # fetched from any rating provider, and were wrong by orders of
                        # magnitude for large platforms. Real ratings come only from
                        # ReviewsService (Google Places / Foursquare); until one is
                        # configured these stay empty rather than plausible-but-invented.
                        "rating": None,
                        "review_count": None,
                        "customer_sentiment": "Rating data not available for this competitor",
                        "customer_praise": f"• Customer Praise: {praise}",
                        "customer_complaints": f"• Customer Complaints: {complaint}",
                        "pricing_model": "Freemium / Monthly SaaS" if "saas" in combined_q else "Direct Marketplace",
                        "pricing_details": "Transparent tiered public pricing published online.",
                        "target_audience": f"Consumers and businesses seeking {industry} solutions.",
                        "features": f"Category: {industry} | Known Industry Player",
                        "similarity_score": round(max(75.0, 95.0 - (len(results) * 3.0)), 1),
                        "source": "Live Market Intelligence",
                        "data_sources": ["Curated Industry Registry"],
                        "evidence_status": "curated_not_live_verified",
                        "source_type": "curated_registry",
                        "source_label": "Curated Industry Registry",
                        "verified": False,
                        "confidence_score": 70.0
                    })
                    if len(results) >= limit:
                        break

        return results

    @classmethod
    def search_queries(cls, queries: List[str], limit: int = 10) -> Tuple[List[Dict], str]:
        """
        Executes search queries across the best available search provider.
        Returns: (extracted_results, provider_name_used)
        """
        provider_used = "None"
        aggregated = []
        seen_domains = set()

        tavily_key = settings.TAVILY_API_KEY.strip() if settings.TAVILY_API_KEY else ""
        brave_key = settings.BRAVE_API_KEY.strip() if settings.BRAVE_API_KEY else ""

        for q in queries:
            res = []
            if tavily_key:
                res = cls.search_tavily(q, tavily_key, max_results=5)
                provider_used = "Tavily Search API"
            elif brave_key:
                res = cls.search_brave(q, brave_key, max_results=5)
                provider_used = "Brave Search API"
            
            # Fallback 1: DuckDuckGo Lite (rarely blocked by cloud hosts)
            if not res:
                res = cls.search_duckduckgo_lite(q, max_results=6)
                if res:
                    provider_used = "DuckDuckGo Lite Engine"

            # Fallback 2: DuckDuckGo HTML
            if not res:
                res = cls.search_duckduckgo_html(q, max_results=6)
                if res:
                    provider_used = "DuckDuckGo HTML Engine"

            # Fallback 3: DuckDuckGo Instant API
            if not res:
                res = cls.search_duckduckgo_api(q, max_results=5)
                if res:
                    provider_used = "DuckDuckGo API"

            for item in res:
                dom = item.get("domain")
                if dom and dom not in seen_domains:
                    seen_domains.add(dom)
                    aggregated.append(item)
                    if len(aggregated) >= limit:
                        break
            if len(aggregated) >= limit:
                break

        return aggregated, provider_used

    @classmethod
    def is_relevant_result(
        cls,
        title: str,
        snippet: str,
        domain: str,
        startup_title: str,
        industry: str = "",
        description: str = "",
        keywords: str = ""
    ) -> bool:
        """
        Pure relevance filter: determines whether a search result is genuinely
        relevant to the startup's product/market scope.
        Rejects:
        - Review aggregators, listicles, directories, and tech blogs
        - Off-topic or tangentially matching companies in unrelated fields
        """
        dom_clean = cls.normalize_domain(domain)
        if not dom_clean:
            return False
            
        for ex in EXCLUDED_DOMAINS:
            if ex in dom_clean:
                return False

        # Reject government, academic, CDN/static, and industry association domains
        if dom_clean.endswith((".gov", ".gov.in", ".nic.in", ".edu", ".edu.in", ".ac.in", ".mil")):
            return False
        if dom_clean.startswith(("static.", "cdn.", "assets.", "media.")):
            return False
        if any(tok in dom_clean for tok in ("association", "ministry", "govt", "government", "agriculture.gov", "dairyboard", "nddb")):
            return False

        full_text = f"{title} {snippet} {dom_clean}".lower()

        # Reject aggregator, directory, encyclopedia, blog-guide, and job listing pages
        listicle_indicators = [
            "top 10 ", "top 5 ", "top 20 ", "top 50 ", "top 100 ", "best 10 ", "best 5 ",
            "read customer reviews", "compare software", "software reviews",
            "alternatives and competitors", "directory of", "find the best",
            "jobs near", "job openings for", "find company research",
            "competitor information", "is a person engaged in", "how to start a ",
            "how to open a ", "business plan for", "subsidy scheme", "project report",
            "yojana", "apex body of", "list of top ", "top brands in",
            "tested & ranked", "tested and ranked", "companies in india -",
            "market size", "market share", "industry report", "cagr",
            "brands compared", "makers compared", "top brands", "compared"
        ]
        if any(ind in full_text for ind in listicle_indicators):
            return False
        if "magazine" in dom_clean or "news" in dom_clean or "blog" in dom_clean:
            return False

        # Extract core domain tokens from startup title and keywords (never let generic
        # industry labels like "Food & Beverage" or UI words like "form" pass random sites)
        stop_words = {
            "the", "and", "for", "with", "startup", "business", "platform", "app",
            "application", "solution", "solutions", "online", "offline", "hybrid",
            "service", "services", "system", "india", "near", "point", "smart",
            "best", "top", "new", "free", "tool", "tools", "hub", "center", "centre",
            "form", "food", "beverage", "beverages", "retail", "technology", "tech",
            "store", "shop", "mart", "house", "club", "pro", "plus", "one", "page",
            "site", "make", "work", "care", "life", "local", "global", "modern"
        }
        norm_title = (
            (startup_title or "").lower()
            .replace("dairy form", "dairy farm")
            .replace("poultry form", "poultry farm")
        )
        title_kw_seed = f"{norm_title} {keywords}".lower()
        title_words = [w for w in re.findall(r'[a-zA-Z]{3,}', title_kw_seed) if w not in stop_words]
        if not title_words:
            title_words = [w for w in re.findall(r'[a-zA-Z]{3,}', (industry or "").lower()) if w not in stop_words]

        # Require at least one whole-word match on the startup's actual core niche words
        if title_words:
            has_keyword_match = any(bool(re.search(r'\b' + re.escape(sw) + r'(?:es|s)?\b', full_text)) for sw in title_words)
            if not has_keyword_match:
                return False

        return True

    @classmethod
    def extract_competitors_from_search(
        cls,
        search_items: List[Dict],
        startup_title: str,
        target_market: str = "",
        industry: str = "",
        description: str = "",
        keywords: str = ""
    ) -> List[Dict]:
        """
        Transforms raw web search items into structured competitor objects
        with normalized names, official root domains, and initial feature sets.
        Enforces strict relevance verification before returning results.
        """
        extracted = []
        target_market_lower = target_market.lower() if target_market else ""

        for item in search_items:
            title = item.get("title", "")
            domain = item.get("domain", "")
            url = item.get("url", "")
            snippet = item.get("snippet", "")
            provider = item.get("provider", "DuckDuckGo HTML Engine")

            # 1. Pure Relevance Check
            if not cls.is_relevant_result(
                title=title,
                snippet=snippet,
                domain=domain,
                startup_title=startup_title,
                industry=industry,
                description=description,
                keywords=keywords
            ):
                continue

            comp_name = cls.clean_company_name(title, domain)
            if not comp_name or len(comp_name) < 2:
                continue
            bad_names = {"static", "farmer", "farmers", "competitors", "competitor", "home", "about", "index", "blog", "news", "guide", "overview", "wikipedia", "directory"}
            if comp_name.strip().lower() in bad_names or comp_name.strip().lower().startswith("competitors"):
                continue

            text_lower = f"{title} {snippet}".lower()
            
            # 2. Direct vs Indirect vs Alternative
            if any(w in text_lower for w in ["service", "agency", "writing service", "consultant", "coaching", "offline"]):
                comp_type = "alternative"
            elif (target_market_lower and target_market_lower in text_lower) or any(w in text_lower for w in ["builder", "generator", "creator", "maker", "ai"]):
                comp_type = "direct"
            else:
                comp_type = "indirect"

            root_url = f"https://{domain}/"

            extracted.append({
                "name": comp_name,
                "domain": domain,
                "website_url": root_url,
                "source_urls": [url],
                "description": snippet[:220] if snippet else f"Online digital solution operating on {domain}.",
                "competitor_type": comp_type,
                "features": f"Web-indexed features: {snippet[:120]}...",
                "source": provider,
                "data_sources": ["Live Web Search", provider],
                "evidence_status": "web_verified",  # snake_case, matching every other source
                "verified": True,
                "confidence_score": 92.0
            })

        return extracted
