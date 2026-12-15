"""
generate_figures.py
===================
Reproducible script to generate publication-quality, grayscale-compatible
vector SVG figures for Vision2Venture_IEEE_Revised from verified project
architecture and experimental evaluation results.
"""
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def save_svg(filename: str, svg_text: str) -> None:
    path = OUT_DIR / filename
    path.write_text(svg_text.strip() + "\n", encoding="utf-8")
    print(f"Generated {path}")


def make_fig1_architecture() -> str:
    return """<svg viewBox="0 0 680 358" xmlns="http://www.w3.org/2000/svg" style="background:#ffffff;border:1px solid #000000;display:block;">
  <defs>
    <marker id="arr" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
      <path d="M0,0 L6,3 L0,6 Z" fill="#000000"/>
    </marker>
  </defs>

  <!-- Tier 1: User, Frontend, Live Services -->
  <rect x="12" y="10" width="165" height="84" rx="2" fill="#ffffff" stroke="#000000" stroke-width="1.1"/>
  <rect x="12" y="10" width="165" height="17" fill="#e6e6e6" stroke="#000000" stroke-width="1.0"/>
  <text x="94.5" y="21.5" font-size="7.8" font-weight="bold" text-anchor="middle" font-family="Times New Roman" fill="#000000">1. USER LAYER</text>
  <text x="19" y="38" font-size="7.2" font-family="Times New Roman" fill="#000000">&#8226; Auth (JWT, Google OAuth, OTP)</text>
  <text x="19" y="51" font-size="7.2" font-family="Times New Roman" fill="#000000">&#8226; Business Idea Submission</text>
  <text x="19" y="64" font-size="7.2" font-family="Times New Roman" fill="#000000">&#8226; Interactive 9-Tab Review</text>
  <text x="19" y="77" font-size="7.2" font-family="Times New Roman" fill="#000000">&#8226; Co-Founder Q&amp;A &amp; PDF Export</text>

  <rect x="197" y="10" width="265" height="84" rx="2" fill="#ffffff" stroke="#000000" stroke-width="1.1"/>
  <rect x="197" y="10" width="265" height="17" fill="#e6e6e6" stroke="#000000" stroke-width="1.0"/>
  <text x="329.5" y="21.5" font-size="7.8" font-weight="bold" text-anchor="middle" font-family="Times New Roman" fill="#000000">2. REACT FRONTEND (React 18 + Vite)</text>
  <rect x="206" y="32" width="76" height="24" rx="2" fill="#f7f7f7" stroke="#444444" stroke-width="0.8"/>
  <text x="244" y="42" font-size="6.8" text-anchor="middle" font-family="Times New Roman">Idea Input</text>
  <text x="244" y="51" font-size="6.8" text-anchor="middle" font-family="Times New Roman">&amp; Validation</text>
  <rect x="291" y="32" width="76" height="24" rx="2" fill="#f7f7f7" stroke="#444444" stroke-width="0.8"/>
  <text x="329" y="42" font-size="6.8" text-anchor="middle" font-family="Times New Roman">Nine-Tab</text>
  <text x="329" y="51" font-size="6.8" text-anchor="middle" font-family="Times New Roman">Dashboard</text>
  <rect x="376" y="32" width="76" height="24" rx="2" fill="#f7f7f7" stroke="#444444" stroke-width="0.8"/>
  <text x="414" y="42" font-size="6.8" text-anchor="middle" font-family="Times New Roman">Leaflet Map</text>
  <text x="414" y="51" font-size="6.8" text-anchor="middle" font-family="Times New Roman">&amp; Chart.js</text>
  <rect x="206" y="62" width="118" height="24" rx="2" fill="#f7f7f7" stroke="#444444" stroke-width="0.8"/>
  <text x="265" y="72" font-size="6.8" text-anchor="middle" font-family="Times New Roman">Source Badges</text>
  <text x="265" y="81" font-size="6.8" text-anchor="middle" font-family="Times New Roman">(Real/AI/Benchmark/Fallback)</text>
  <rect x="334" y="62" width="118" height="24" rx="2" fill="#f7f7f7" stroke="#444444" stroke-width="0.8"/>
  <text x="393" y="72" font-size="6.8" text-anchor="middle" font-family="Times New Roman">AI Co-Founder Chatbot</text>
  <text x="393" y="81" font-size="6.8" text-anchor="middle" font-family="Times New Roman">&amp; Report Download</text>

  <rect x="482" y="10" width="186" height="84" rx="2" fill="#ffffff" stroke="#000000" stroke-width="1.1"/>
  <rect x="482" y="10" width="186" height="17" fill="#e6e6e6" stroke="#000000" stroke-width="1.0"/>
  <text x="575" y="21.5" font-size="7.8" font-weight="bold" text-anchor="middle" font-family="Times New Roman" fill="#000000">3. LIVE PUBLIC SERVICES</text>
  <text x="489" y="38" font-size="7.1" font-family="Times New Roman" fill="#000000">&#8226; HERE, TomTom &amp; OSM Overpass</text>
  <text x="489" y="50" font-size="7.1" font-family="Times New Roman" fill="#000000">&#8226; Google Trends (Search Interest)</text>
  <text x="489" y="62" font-size="7.1" font-family="Times New Roman" fill="#000000">&#8226; World Bank Macro Indicators</text>
  <text x="489" y="74" font-size="7.1" font-family="Times New Roman" fill="#000000">&#8226; Google News &amp; Wikipedia</text>
  <text x="489" y="86" font-size="7.1" font-family="Times New Roman" fill="#000000">&#8226; DuckDuckGo / Tavily / Brave</text>

  <line x1="177" y1="52" x2="195" y2="52" stroke="#000000" stroke-width="1.1" marker-end="url(#arr)"/>
  <line x1="482" y1="52" x2="464" y2="52" stroke="#000000" stroke-width="1.1" marker-end="url(#arr)"/>

  <!-- Tier 2: FastAPI Orchestrator -->
  <rect x="92" y="112" width="496" height="44" rx="2" fill="#f7f7f7" stroke="#000000" stroke-width="1.1"/>
  <rect x="92" y="112" width="496" height="15" fill="#d9d9d9" stroke="#000000" stroke-width="1.0"/>
  <text x="340" y="122.5" font-size="7.8" font-weight="bold" text-anchor="middle" font-family="Times New Roman" fill="#000000">4. FASTAPI BACKEND ORCHESTRATOR (Async Workflow &amp; Status Polling)</text>
  <text x="175" y="142" font-size="7.1" text-anchor="middle" font-family="Times New Roman">TF-IDF + Domain-Boost NLP</text>
  <text x="175" y="151" font-size="6.7" text-anchor="middle" font-family="Times New Roman">(Keyword &amp; Sector Routing)</text>
  <line x1="252" y1="130" x2="252" y2="152" stroke="#888888" stroke-width="0.8"/>
  <text x="340" y="142" font-size="7.1" text-anchor="middle" font-family="Times New Roman">Selective Live Disk Cache</text>
  <text x="340" y="151" font-size="6.7" text-anchor="middle" font-family="Times New Roman">(Caches Verified Live Hits Only)</text>
  <line x1="428" y1="130" x2="428" y2="152" stroke="#888888" stroke-width="0.8"/>
  <text x="508" y="142" font-size="7.1" text-anchor="middle" font-family="Times New Roman">Provenance &amp; Null-Safety</text>
  <text x="508" y="151" font-size="6.7" text-anchor="middle" font-family="Times New Roman">(ReportLab Multi-Page PDF)</text>

  <line x1="329.5" y1="94" x2="329.5" y2="110" stroke="#000000" stroke-width="1.1" marker-end="url(#arr)"/>
  <line x1="575" y1="94" x2="520" y2="110" stroke="#000000" stroke-width="1.0" marker-end="url(#arr)"/>

  <!-- Tier 3: Data, ML & Competitor, Financial & LLM -->
  <rect x="12" y="176" width="206" height="92" rx="2" fill="#ffffff" stroke="#000000" stroke-width="1.1"/>
  <rect x="12" y="176" width="206" height="17" fill="#d9d9d9" stroke="#000000" stroke-width="1.0"/>
  <text x="115" y="187.5" font-size="7.8" font-weight="bold" text-anchor="middle" font-family="Times New Roman">5. DATABASE &amp; DATASETS</text>
  <text x="19" y="204" font-size="7.1" font-family="Times New Roman">&#8226; MySQL (Local / Aiven Cloud)</text>
  <text x="19" y="216" font-size="7.1" font-family="Times New Roman">&#8226; Crunchbase Exits (923 labelled)</text>
  <text x="19" y="228" font-size="7.1" font-family="Times New Roman">&#8226; Unicorn Companies (1,037)</text>
  <text x="19" y="240" font-size="7.1" font-family="Times New Roman">&#8226; Indian Startup Funding (3,044)</text>
  <text x="19" y="252" font-size="7.1" font-family="Times New Roman">&#8226; Y Combinator Corpus (5,997+)</text>
  <text x="19" y="264" font-size="7.1" font-family="Times New Roman">&#8226; MoSPI HCES 2023-24 &amp; IBEF</text>

  <rect x="237" y="176" width="206" height="92" rx="2" fill="#ffffff" stroke="#000000" stroke-width="1.1"/>
  <rect x="237" y="176" width="206" height="17" fill="#d9d9d9" stroke="#000000" stroke-width="1.0"/>
  <text x="340" y="187.5" font-size="7.8" font-weight="bold" text-anchor="middle" font-family="Times New Roman">6. ML &amp; COMPETITOR ENGINE</text>
  <text x="244" y="204" font-size="7.1" font-family="Times New Roman">&#8226; 20-Dim Feature Standardization</text>
  <text x="244" y="216" font-size="7.1" font-family="Times New Roman">&#8226; Soft-Voting Classifier (GBDT+RF)</text>
  <text x="244" y="228" font-size="7.1" font-family="Times New Roman">&#8226; 5 Multi-Output Regressors</text>
  <text x="244" y="240" font-size="7.1" font-family="Times New Roman">&#8226; Haversine Radius Filter (1-50 km)</text>
  <text x="244" y="252" font-size="7.1" font-family="Times New Roman">&#8226; ~110 m Coordinate + Name Dedupe</text>
  <text x="244" y="264" font-size="7.1" font-family="Times New Roman">&#8226; Online Web + YC Corpus Match</text>

  <rect x="462" y="176" width="206" height="92" rx="2" fill="#ffffff" stroke="#000000" stroke-width="1.1"/>
  <rect x="462" y="176" width="206" height="17" fill="#d9d9d9" stroke="#000000" stroke-width="1.0"/>
  <text x="565" y="187.5" font-size="7.8" font-weight="bold" text-anchor="middle" font-family="Times New Roman">7. FINANCIAL &amp; LLM SYNTHESIS</text>
  <text x="469" y="204" font-size="7.1" font-family="Times New Roman">&#8226; India Financial &amp; Break-Even Engine</text>
  <text x="469" y="216" font-size="7.1" font-family="Times New Roman">&#8226; HCES MPCE + IBEF + FEDAI FX</text>
  <text x="469" y="228" font-size="7.1" font-family="Times New Roman">&#8226; NVIDIA (Primary) + Groq Failover</text>
  <text x="469" y="240" font-size="7.1" font-family="Times New Roman">&#8226; Low-Temp Grounded Prompting</text>
  <text x="469" y="252" font-size="7.1" font-family="Times New Roman">&#8226; SWOT, Business Model, Roadmap</text>
  <text x="469" y="264" font-size="7.1" font-family="Times New Roman">&#8226; Labelled Template Fallback</text>

  <line x1="210" y1="156" x2="140" y2="174" stroke="#000000" stroke-width="1.1" marker-end="url(#arr)"/>
  <line x1="340" y1="156" x2="340" y2="174" stroke="#000000" stroke-width="1.1" marker-end="url(#arr)"/>
  <line x1="470" y1="156" x2="540" y2="174" stroke="#000000" stroke-width="1.1" marker-end="url(#arr)"/>

  <!-- Tier 4: Source-Labelled Outputs -->
  <rect x="12" y="286" width="656" height="62" rx="2" fill="#ffffff" stroke="#000000" stroke-width="1.1"/>
  <rect x="12" y="286" width="656" height="16" fill="#e6e6e6" stroke="#000000" stroke-width="1.0"/>
  <text x="340" y="297" font-size="7.8" font-weight="bold" text-anchor="middle" font-family="Times New Roman">8. SOURCE-LABELLED OUTPUTS &amp; REPORT GENERATION</text>

  <rect x="22" y="308" width="122" height="32" rx="2" fill="#f7f7f7" stroke="#333333" stroke-width="0.8"/>
  <text x="83" y="321" font-size="7.0" font-weight="bold" text-anchor="middle" font-family="Times New Roman">Viability Score</text>
  <text x="83" y="332" font-size="6.6" text-anchor="middle" font-family="Times New Roman">77.30% Acc / 0.840 AUC</text>

  <rect x="151" y="308" width="122" height="32" rx="2" fill="#f7f7f7" stroke="#333333" stroke-width="0.8"/>
  <text x="212" y="321" font-size="7.0" font-weight="bold" text-anchor="middle" font-family="Times New Roman">Risk &amp; Feasibility</text>
  <text x="212" y="332" font-size="6.6" text-anchor="middle" font-family="Times New Roman">4/4 Directional Checks</text>

  <rect x="280" y="308" width="122" height="32" rx="2" fill="#f7f7f7" stroke="#333333" stroke-width="0.8"/>
  <text x="341" y="321" font-size="7.0" font-weight="bold" text-anchor="middle" font-family="Times New Roman">Market &amp; Catchment</text>
  <text x="341" y="332" font-size="6.6" text-anchor="middle" font-family="Times New Roman">HCES + IBEF Sizing</text>

  <rect x="409" y="308" width="122" height="32" rx="2" fill="#f7f7f7" stroke="#333333" stroke-width="0.8"/>
  <text x="470" y="321" font-size="7.0" font-weight="bold" text-anchor="middle" font-family="Times New Roman">Competitor Radar</text>
  <text x="470" y="332" font-size="6.6" text-anchor="middle" font-family="Times New Roman">HERE/TomTom/OSM/YC</text>

  <rect x="538" y="308" width="120" height="32" rx="2" fill="#f7f7f7" stroke="#333333" stroke-width="0.8"/>
  <text x="598" y="321" font-size="7.0" font-weight="bold" text-anchor="middle" font-family="Times New Roman">Financials &amp; PDF</text>
  <text x="598" y="332" font-size="6.6" text-anchor="middle" font-family="Times New Roman">Break-Even + ReportLab</text>

  <line x1="115" y1="268" x2="115" y2="284" stroke="#000000" stroke-width="1.1" marker-end="url(#arr)"/>
  <line x1="340" y1="268" x2="340" y2="284" stroke="#000000" stroke-width="1.1" marker-end="url(#arr)"/>
  <line x1="565" y1="268" x2="565" y2="284" stroke="#000000" stroke-width="1.1" marker-end="url(#arr)"/>
</svg>"""


def make_fig2_model_performance() -> str:
    # Bar chart: Hold-out Accuracy (77.30%, n=185), 5-Fold CV Accuracy (75.95% +/- 3.32%, N=923),
    # Hold-out Majority Baseline (64.86%, n=185), Dataset Majority Baseline (64.68%, N=923)
    return """<svg viewBox="0 0 360 175" xmlns="http://www.w3.org/2000/svg" style="background:#ffffff;border:1px solid #000000;display:block;">
  <text x="185" y="14" font-size="8.4" font-weight="bold" text-anchor="middle" font-family="Times New Roman" fill="#000000">Success Classifier Accuracy vs. Majority Baselines (%)</text>
  <!-- Axes -->
  <line x1="48" y1="24" x2="48" y2="128" stroke="#000000" stroke-width="1"/>
  <line x1="48" y1="128" x2="344" y2="128" stroke="#000000" stroke-width="1"/>
  <!-- Y gridlines: 50% to 90% (y=128 is 50%, y=28 is 90% -> 2.5px per %) -->
  <line x1="48" y1="103" x2="344" y2="103" stroke="#dddddd" stroke-dasharray="2,2"/>
  <line x1="48" y1="78" x2="344" y2="78" stroke="#dddddd" stroke-dasharray="2,2"/>
  <line x1="48" y1="53" x2="344" y2="53" stroke="#dddddd" stroke-dasharray="2,2"/>
  <line x1="48" y1="28" x2="344" y2="28" stroke="#dddddd" stroke-dasharray="2,2"/>
  <text x="43" y="131" font-size="7.2" text-anchor="end" font-family="Times New Roman">50%</text>
  <text x="43" y="106" font-size="7.2" text-anchor="end" font-family="Times New Roman">60%</text>
  <text x="43" y="81" font-size="7.2" text-anchor="end" font-family="Times New Roman">70%</text>
  <text x="43" y="56" font-size="7.2" text-anchor="end" font-family="Times New Roman">80%</text>
  <text x="43" y="31" font-size="7.2" text-anchor="end" font-family="Times New Roman">90%</text>

  <!-- Bar 1: Hold-out Acc 77.30% -> y = 128 - (27.30 * 2.5) = 59.75 -->
  <rect x="68" y="59.75" width="44" height="68.25" fill="#1a1a1a" stroke="#000000" stroke-width="0.8"/>
  <text x="90" y="55" font-size="7.3" font-weight="bold" text-anchor="middle" font-family="Times New Roman">77.30%</text>
  <text x="90" y="140" font-size="7.0" text-anchor="middle" font-family="Times New Roman">Hold-Out</text>
  <text x="90" y="149" font-size="6.7" text-anchor="middle" font-family="Times New Roman">(n = 185)</text>

  <!-- Bar 2: 5-Fold CV 75.95% +/- 3.32% -> y = 128 - (25.95 * 2.5) = 63.125; err +/- 8.3px -->
  <rect x="142" y="63.1" width="44" height="64.9" fill="#595959" stroke="#000000" stroke-width="0.8"/>
  <line x1="164" y1="54.8" x2="164" y2="71.4" stroke="#000000" stroke-width="1.1"/>
  <line x1="159" y1="54.8" x2="169" y2="54.8" stroke="#000000" stroke-width="1.1"/>
  <line x1="159" y1="71.4" x2="169" y2="71.4" stroke="#000000" stroke-width="1.1"/>
  <text x="164" y="50" font-size="7.1" font-weight="bold" text-anchor="middle" font-family="Times New Roman">75.95%&#177;3.32%</text>
  <text x="164" y="140" font-size="7.0" text-anchor="middle" font-family="Times New Roman">5-Fold CV</text>
  <text x="164" y="149" font-size="6.7" text-anchor="middle" font-family="Times New Roman">(N = 923)</text>

  <!-- Bar 3: Hold-out Majority 64.86% -> y = 128 - (14.86 * 2.5) = 90.85 -->
  <rect x="216" y="90.85" width="44" height="37.15" fill="#b3b3b3" stroke="#000000" stroke-width="0.8"/>
  <text x="238" y="86" font-size="7.2" text-anchor="middle" font-family="Times New Roman">64.86%</text>
  <text x="238" y="140" font-size="7.0" text-anchor="middle" font-family="Times New Roman">Hold-Out Maj.</text>
  <text x="238" y="149" font-size="6.7" text-anchor="middle" font-family="Times New Roman">(n = 185)</text>

  <!-- Bar 4: Full Majority 64.68% -> y = 128 - (14.68 * 2.5) = 91.3 -->
  <rect x="286" y="91.3" width="44" height="36.7" fill="#e6e6e6" stroke="#000000" stroke-width="0.8"/>
  <text x="308" y="86.5" font-size="7.2" text-anchor="middle" font-family="Times New Roman">64.68%</text>
  <text x="308" y="140" font-size="7.0" text-anchor="middle" font-family="Times New Roman">Dataset Maj.</text>
  <text x="308" y="149" font-size="6.7" text-anchor="middle" font-family="Times New Roman">(N = 923)</text>

  <text x="196" y="166" font-size="6.8" text-anchor="middle" font-family="Times New Roman" fill="#333333">Error bar denotes 1 SD across 5 stratified folds; y-axis starts at 50%.</text>
</svg>"""


def make_fig3_confusion_matrix() -> str:
    return """<svg viewBox="0 0 340 155" xmlns="http://www.w3.org/2000/svg" style="background:#ffffff;border:1px solid #000000;display:block;">
  <text x="170" y="14" font-size="8.4" font-weight="bold" text-anchor="middle" font-family="Times New Roman">Hold-Out Confusion Matrix Heatmap (n = 185)</text>
  <text x="200" y="29" font-size="7.6" font-weight="bold" text-anchor="middle" font-family="Times New Roman">Predicted Class</text>
  <text x="150" y="42" font-size="7.4" text-anchor="middle" font-family="Times New Roman">Closed</text>
  <text x="250" y="42" font-size="7.4" text-anchor="middle" font-family="Times New Roman">Acquired</text>

  <text x="22" y="90" font-size="7.6" font-weight="bold" text-anchor="middle" font-family="Times New Roman" transform="rotate(-90 22 90)">Actual Class</text>
  <text x="92" y="72" font-size="7.4" text-anchor="end" font-family="Times New Roman">Closed</text>
  <text x="92" y="116" font-size="7.4" text-anchor="end" font-family="Times New Roman">Acquired</text>

  <!-- Cell (0,0): 38 (58.5% of Closed) -->
  <rect x="100" y="48" width="100" height="42" fill="#bfbfbf" stroke="#000000" stroke-width="0.9"/>
  <text x="150" y="67" font-size="10.0" font-weight="bold" text-anchor="middle" font-family="Times New Roman" fill="#000000">38</text>
  <text x="150" y="80" font-size="7.0" text-anchor="middle" font-family="Times New Roman" fill="#000000">(58.5% row)</text>

  <!-- Cell (0,1): 27 (41.5% of Closed) -->
  <rect x="200" y="48" width="100" height="42" fill="#e6e6e6" stroke="#000000" stroke-width="0.9"/>
  <text x="250" y="67" font-size="10.0" font-weight="bold" text-anchor="middle" font-family="Times New Roman" fill="#000000">27</text>
  <text x="250" y="80" font-size="7.0" text-anchor="middle" font-family="Times New Roman" fill="#000000">(41.5% row)</text>

  <!-- Cell (1,0): 15 (12.5% of Acquired) -->
  <rect x="100" y="90" width="100" height="42" fill="#f2f2f2" stroke="#000000" stroke-width="0.9"/>
  <text x="150" y="109" font-size="10.0" font-weight="bold" text-anchor="middle" font-family="Times New Roman" fill="#000000">15</text>
  <text x="150" y="122" font-size="7.0" text-anchor="middle" font-family="Times New Roman" fill="#000000">(12.5% row)</text>

  <!-- Cell (1,1): 105 (87.5% of Acquired) -->
  <rect x="200" y="90" width="100" height="42" fill="#333333" stroke="#000000" stroke-width="0.9"/>
  <text x="250" y="109" font-size="10.0" font-weight="bold" text-anchor="middle" font-family="Times New Roman" fill="#ffffff">105</text>
  <text x="250" y="122" font-size="7.0" text-anchor="middle" font-family="Times New Roman" fill="#ffffff">(87.5% row)</text>

  <text x="170" y="146" font-size="6.8" text-anchor="middle" font-family="Times New Roman" fill="#333333">Darker shading indicates higher sample count (Accuracy = 143/185 = 77.30%).</text>
</svg>"""


def make_fig4_strong_vs_weak() -> str:
    # Feasibility: 83.3 vs 64.4 | Investor: 70.4 vs 65.0 | Market Opp: 75.2 vs 65.0 | Overall Risk (lower better): 40.3 vs 52.1
    return """<svg viewBox="0 0 360 172" xmlns="http://www.w3.org/2000/svg" style="background:#ffffff;border:1px solid #000000;display:block;">
  <text x="180" y="14" font-size="8.2" font-weight="bold" text-anchor="middle" font-family="Times New Roman">Strong vs. Weak Candidate Venture (Directional Sanity Check)</text>
  <!-- Legend -->
  <rect x="85" y="21" width="10" height="8" fill="#1a1a1a" stroke="#000000" stroke-width="0.6"/>
  <text x="99" y="28" font-size="7.2" font-family="Times New Roman">Strong Venture Profile</text>
  <rect x="200" y="21" width="10" height="8" fill="#cccccc" stroke="#000000" stroke-width="0.6"/>
  <text x="214" y="28" font-size="7.2" font-family="Times New Roman">Weak Venture Profile</text>

  <!-- Axes: y=132 is 0, y=38 is 100 -> 0.94px per unit -->
  <line x1="42" y1="36" x2="42" y2="132" stroke="#000000" stroke-width="1"/>
  <line x1="42" y1="132" x2="346" y2="132" stroke="#000000" stroke-width="1"/>
  <line x1="42" y1="108.5" x2="346" y2="108.5" stroke="#e0e0e0" stroke-dasharray="2,2"/>
  <line x1="42" y1="85" x2="346" y2="85" stroke="#e0e0e0" stroke-dasharray="2,2"/>
  <line x1="42" y1="61.5" x2="346" y2="61.5" stroke="#e0e0e0" stroke-dasharray="2,2"/>
  <line x1="42" y1="38" x2="346" y2="38" stroke="#e0e0e0" stroke-dasharray="2,2"/>
  <text x="37" y="135" font-size="7.0" text-anchor="end" font-family="Times New Roman">0</text>
  <text x="37" y="111.5" font-size="7.0" text-anchor="end" font-family="Times New Roman">25</text>
  <text x="37" y="88" font-size="7.0" text-anchor="end" font-family="Times New Roman">50</text>
  <text x="37" y="64.5" font-size="7.0" text-anchor="end" font-family="Times New Roman">75</text>
  <text x="37" y="41" font-size="7.0" text-anchor="end" font-family="Times New Roman">100</text>

  <!-- Group 1: Feasibility 83.3 (h=78.3, y=53.7) vs 64.4 (h=60.5, y=71.5) -->
  <rect x="58" y="53.7" width="24" height="78.3" fill="#1a1a1a" stroke="#000000" stroke-width="0.7"/>
  <text x="70" y="50" font-size="6.8" font-weight="bold" text-anchor="middle" font-family="Times New Roman">83.3</text>
  <rect x="85" y="71.5" width="24" height="60.5" fill="#cccccc" stroke="#000000" stroke-width="0.7"/>
  <text x="97" y="68" font-size="6.8" text-anchor="middle" font-family="Times New Roman">64.4</text>
  <text x="83.5" y="143" font-size="7.1" text-anchor="middle" font-family="Times New Roman">Feasibility (&#8593;)</text>

  <!-- Group 2: Investor 70.4 (h=66.2, y=65.8) vs 65.0 (h=61.1, y=70.9) -->
  <rect x="132" y="65.8" width="24" height="66.2" fill="#1a1a1a" stroke="#000000" stroke-width="0.7"/>
  <text x="144" y="62" font-size="6.8" font-weight="bold" text-anchor="middle" font-family="Times New Roman">70.4</text>
  <rect x="159" y="70.9" width="24" height="61.1" fill="#cccccc" stroke="#000000" stroke-width="0.7"/>
  <text x="171" y="67.5" font-size="6.8" text-anchor="middle" font-family="Times New Roman">65.0</text>
  <text x="157.5" y="143" font-size="7.1" text-anchor="middle" font-family="Times New Roman">Investor (&#8593;)</text>

  <!-- Group 3: Market Opp 75.2 (h=70.7, y=61.3) vs 65.0 (h=61.1, y=70.9) -->
  <rect x="206" y="61.3" width="24" height="70.7" fill="#1a1a1a" stroke="#000000" stroke-width="0.7"/>
  <text x="218" y="57.5" font-size="6.8" font-weight="bold" text-anchor="middle" font-family="Times New Roman">75.2</text>
  <rect x="233" y="70.9" width="24" height="61.1" fill="#cccccc" stroke="#000000" stroke-width="0.7"/>
  <text x="245" y="67.5" font-size="6.8" text-anchor="middle" font-family="Times New Roman">65.0</text>
  <text x="231.5" y="143" font-size="7.1" text-anchor="middle" font-family="Times New Roman">Market Opp. (&#8593;)</text>

  <!-- Group 4: Overall Risk (lower better) 40.3 (h=37.9, y=94.1) vs 52.1 (h=49.0, y=83.0) -->
  <rect x="280" y="94.1" width="24" height="37.9" fill="#1a1a1a" stroke="#000000" stroke-width="0.7"/>
  <text x="292" y="90.5" font-size="6.8" font-weight="bold" text-anchor="middle" font-family="Times New Roman">40.3</text>
  <rect x="307" y="83.0" width="24" height="49.0" fill="#cccccc" stroke="#000000" stroke-width="0.7"/>
  <text x="319" y="79.5" font-size="6.8" text-anchor="middle" font-family="Times New Roman">52.1</text>
  <text x="305.5" y="143" font-size="7.1" text-anchor="middle" font-family="Times New Roman">Overall Risk (&#8595;)</text>

  <text x="194" y="160" font-size="6.8" text-anchor="middle" font-family="Times New Roman" fill="#333333">(&#8593;) Higher is preferable; (&#8595;) Lower risk is preferable. Directional sanity check only.</text>
</svg>"""


def make_fig5_feature_importance() -> str:
    return """<svg viewBox="0 0 360 156" xmlns="http://www.w3.org/2000/svg" style="background:#ffffff;border:1px solid #000000;display:block;">
  <text x="185" y="14" font-size="8.2" font-weight="bold" text-anchor="middle" font-family="Times New Roman">Approximate Impurity-Based Feature Importance (%)</text>
  <line x1="125" y1="22" x2="125" y2="124" stroke="#000000" stroke-width="1"/>
  <line x1="125" y1="124" x2="342" y2="124" stroke="#000000" stroke-width="1"/>
  <line x1="205" y1="22" x2="205" y2="124" stroke="#cccccc" stroke-dasharray="2,2"/>
  <line x1="285" y1="22" x2="285" y2="124" stroke="#cccccc" stroke-dasharray="2,2"/>
  <text x="125" y="135" font-size="7.0" text-anchor="middle" font-family="Times New Roman">0%</text>
  <text x="205" y="135" font-size="7.0" text-anchor="middle" font-family="Times New Roman">10%</text>
  <text x="285" y="135" font-size="7.0" text-anchor="middle" font-family="Times New Roman">20%</text>

  <text x="119" y="38" font-size="7.4" text-anchor="end" font-family="Courier New, monospace">revenue_efficiency</text>
  <rect x="125" y="28" width="160" height="13" fill="#1a1a1a" stroke="#000000" stroke-width="0.6"/>
  <text x="290" y="38" font-size="7.2" font-family="Times New Roman">~20%</text>

  <text x="119" y="58" font-size="7.4" text-anchor="end" font-family="Courier New, monospace">experience_x_rounds</text>
  <rect x="125" y="48" width="120" height="13" fill="#404040" stroke="#000000" stroke-width="0.6"/>
  <text x="250" y="58" font-size="7.2" font-family="Times New Roman">~15%</text>

  <text x="119" y="78" font-size="7.4" text-anchor="end" font-family="Courier New, monospace">funding_efficiency</text>
  <rect x="125" y="68" width="96" height="13" fill="#666666" stroke="#000000" stroke-width="0.6"/>
  <text x="226" y="78" font-size="7.2" font-family="Times New Roman">~12%</text>

  <text x="119" y="98" font-size="7.4" text-anchor="end" font-family="Courier New, monospace">traction_per_team</text>
  <rect x="125" y="88" width="72" height="13" fill="#8c8c8c" stroke="#000000" stroke-width="0.6"/>
  <text x="202" y="98" font-size="7.2" font-family="Times New Roman">~9%</text>

  <text x="119" y="118" font-size="7.4" text-anchor="end" font-family="Courier New, monospace">funding_rounds (raw)</text>
  <rect x="125" y="108" width="8" height="13" fill="#cccccc" stroke="#000000" stroke-width="0.6"/>
  <text x="138" y="118" font-size="7.2" font-family="Times New Roman">~1%</text>

  <text x="185" y="148" font-size="6.8" text-anchor="middle" font-family="Times New Roman" fill="#333333">Mean decrease in Gini impurity (descriptive of model splits, not causal).</text>
</svg>"""


if __name__ == "__main__":
    save_svg("fig1_architecture.svg", make_fig1_architecture())
    save_svg("fig2_model_performance.svg", make_fig2_model_performance())
    save_svg("fig3_confusion_matrix.svg", make_fig3_confusion_matrix())
    save_svg("fig4_strong_vs_weak.svg", make_fig4_strong_vs_weak())
    save_svg("fig5_feature_importance.svg", make_fig5_feature_importance())
    print("All 5 grayscale publication figures generated successfully.")
