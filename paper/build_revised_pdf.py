"""
build_revised_pdf.py
====================
Compiles Vision2Venture_IEEE_Revised.pdf in strict A4 two-column IEEE
conference layout from the exact content of Vision2Venture_IEEE_Revised.tex
and the generated vector SVG figures in figures/.
"""
import subprocess
from pathlib import Path

PAPER_DIR = Path(__file__).resolve().parent
FIG_DIR = PAPER_DIR / "figures"
HTML_PATH = PAPER_DIR / "Vision2Venture_IEEE_Revised.html"
PDF_PATH = PAPER_DIR / "Vision2Venture_IEEE_Revised.pdf"

fig1 = (FIG_DIR / "fig1_architecture.svg").read_text(encoding="utf-8")
fig2 = (FIG_DIR / "fig2_model_performance.svg").read_text(encoding="utf-8")
fig3 = (FIG_DIR / "fig3_confusion_matrix.svg").read_text(encoding="utf-8")
fig4 = (FIG_DIR / "fig4_strong_vs_weak.svg").read_text(encoding="utf-8")
fig5 = (FIG_DIR / "fig5_feature_importance.svg").read_text(encoding="utf-8")

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Vision2Venture: AI-Driven Business Intelligence and Startup Strategy Platform</title>
<style>
  @page {{
    size: A4;
    margin: 19mm 14.3mm 24mm 14.3mm;
  }}
  body {{
    font-family: "Times New Roman", Times, serif;
    font-size: 10pt;
    line-height: 1.24;
    color: #000000;
    margin: 0;
    padding: 0;
  }}
  .title-block {{
    text-align: center;
    margin-bottom: 10px;
  }}
  .paper-title {{
    font-size: 18pt;
    font-weight: normal;
    line-height: 1.16;
    margin-bottom: 10px;
  }}
  .authors-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px 26px;
    width: 86%;
    margin: 0 auto 10px auto;
    font-size: 9.0pt;
  }}
  .author-card {{
    line-height: 1.18;
  }}
  .author-name {{
    font-size: 9.6pt;
  }}
  .author-affil {{
    font-style: italic;
  }}
  .two-col {{
    column-count: 2;
    column-gap: 0.20in;
    text-align: justify;
  }}
  .span-all {{
    column-span: all;
    margin: 5px 0 7px 0;
  }}
  .abstract {{
    font-size: 8.6pt;
    line-height: 1.18;
    margin-bottom: 6px;
    font-weight: bold;
  }}
  .abstract span.norm {{
    font-weight: bold;
  }}
  .abstract em.lead {{
    font-style: italic;
  }}
  .keywords {{
    font-size: 8.5pt;
    margin-bottom: 8px;
    font-weight: bold;
  }}
  .keywords em.lead {{
    font-style: italic;
  }}
  h1 {{
    font-size: 9.8pt;
    font-weight: normal;
    text-transform: uppercase;
    text-align: center;
    margin: 8px 0 4px 0;
    letter-spacing: 0.25px;
    break-after: avoid;
  }}
  h2 {{
    font-size: 9.3pt;
    font-weight: normal;
    font-style: italic;
    margin: 6px 0 3px 0;
    break-after: avoid;
  }}
  p {{
    margin: 0 0 4.5px 0;
    text-indent: 1.1em;
  }}
  p.no-indent {{
    text-indent: 0;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 3px 0 6px 0;
    font-size: 7.9pt;
    line-height: 1.14;
    break-inside: avoid;
  }}
  th, td {{
    padding: 2.5px 3.5px;
    text-align: left;
    vertical-align: top;
    border-bottom: 0.4pt solid #888888;
  }}
  th {{
    border-top: 1.2pt solid #000000;
    border-bottom: 0.8pt solid #000000;
    font-weight: bold;
  }}
  tr:last-child td {{
    border-bottom: 1.2pt solid #000000;
  }}
  .table-caption {{
    text-align: center;
    font-size: 7.9pt;
    text-transform: uppercase;
    margin: 5px 0 2px 0;
    break-after: avoid;
  }}
  .fig-box {{
    margin: 5px 0 6px 0;
    text-align: center;
    break-inside: avoid;
  }}
  .fig-box svg {{
    width: 100%;
    height: auto;
    margin: 0 auto;
  }}
  .fig-box.narrow svg {{
    width: 98%;
  }}
  .fig-caption {{
    font-size: 7.9pt;
    text-align: justify;
    margin-top: 3px;
  }}
  .eq-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin: 4px 0;
    font-style: italic;
    font-size: 8.9pt;
    break-inside: avoid;
  }}
  .eq-body {{
    flex: 1;
    text-align: center;
  }}
  .eq-num {{
    width: 24px;
    text-align: right;
    font-style: normal;
  }}
  .refs {{
    font-size: 7.9pt;
    line-height: 1.15;
    text-align: left;
  }}
  .refs ol {{
    margin: 2px 0 0 1.4em;
    padding: 0;
  }}
  .refs li {{
    margin-bottom: 2.2px;
  }}
  code {{
    font-family: "Courier New", monospace;
    font-size: 7.9pt;
  }}
</style>
</head>
<body>

<div class="title-block">
  <div class="paper-title">Vision2Venture: AI-Driven Business Intelligence<br>and Startup Strategy Platform</div>
  <div class="authors-grid">
    <div class="author-card">
      <div class="author-name">Bhavana Munaga</div>
      <div class="author-affil">Computer Science and Engineering</div>
      <div class="author-affil">Vignan's LARA Institute of Technology and Science</div>
      <div class="author-affil">Vadlamudi, AP, India</div>
      <div>munagabhavana5@gmail.com</div>
    </div>
    <div class="author-card">
      <div class="author-name">Motupalli Devendra Babu</div>
      <div class="author-affil">Computer Science and Engineering</div>
      <div class="author-affil">Vignan's LARA Institute of Technology and Science</div>
      <div class="author-affil">Vadlamudi, AP, India</div>
      <div>devendrababumotupalli@gmail.com</div>
    </div>
    <div class="author-card">
      <div class="author-name">Mudavath Nagalakshmi</div>
      <div class="author-affil">Computer Science and Engineering</div>
      <div class="author-affil">Vignan's LARA Institute of Technology and Science</div>
      <div class="author-affil">Vadlamudi, AP, India</div>
      <div>nagalakshmimudavath3108@gmail.com</div>
    </div>
    <div class="author-card">
      <div class="author-name">Osuri Yaswanth</div>
      <div class="author-affil">Computer Science and Engineering</div>
      <div class="author-affil">Vignan's LARA Institute of Technology and Science</div>
      <div class="author-affil">Vadlamudi, AP, India</div>
      <div>yaswanthosuri55@gmail.com</div>
    </div>
  </div>
</div>

<div class="two-col">

<div class="abstract">
  <em class="lead">Abstract</em>—Many early-stage ventures close within their initial years due to miscalibrated demand, rapid capital depletion, or strong nearby competition. Conventional screening tools typically fit a single classifier to static historical records and emit one coarse label, offering founders limited diagnostic insight and no transparency regarding data origins. This paper presents Vision2Venture, a deployed full-stack decision-support platform that explicitly separates measured facts from analytical estimates. Prior to model inference, asynchronous collectors assemble live public signals—search interest trajectories, national economic indicators, sector news, and nearby competitors—to ground a natural-language parser, a six-model <code>scikit-learn</code> suite, and a rule-based Indian financial engine anchored in official household spending and sector statistics. Every output field carries a source badge (<i>Real Data</i>, <i>AI-Grounded</i>, <i>Benchmark</i>, or <i>Fallback</i>), and metrics lacking genuine evidence remain <code>null</code> rather than being fabricated. Evaluated on 923 Crunchbase firms with resolved outcomes, a soft-voting ensemble of gradient boosting and random forest distinguishes acquired firms from closed ones with 77.30% hold-out accuracy (<i>n</i> = 185), 75.95% &#177; 3.32% five-fold cross-validation accuracy, an F1-score of 0.833, and an ROC-AUC of 0.840, surpassing the 64.68% dataset majority-class baseline (64.86% on the hold-out split). Five parallel multi-output regressors score risk, feasibility, investor readiness, market opportunity, and break-even horizon, passing all four directional sanity checks.
</div>

<div class="keywords">
  <em class="lead">Index Terms</em>—Startup viability prediction, ensemble learning, data provenance, live data grounding, geospatial competitor clustering, multi-output regression, Indian market sizing.
</div>

<h1>I. Introduction</h1>
<p class="no-indent">Early-stage enterprises drive regional employment, commercialize academic research, and stimulate market competition, prompting governments and incubators to support young firms through grants, tax incentives, and regulatory sandboxes [1]. Conventional startup evaluation relies on manual due diligence by angel investors, venture funds, and lenders, which is time-consuming and susceptible to cognitive bias when screening hundreds of proposals. To improve speed and consistency, computational approaches have framed venture assessment using historical startup registries, statistical ratio analysis, structured founder and funding attributes, and supervised machine learning classifiers [2]–[5].</p>
<p>Despite promising classification performance on historical benchmarks, existing computational screening systems exhibit several practical limitations. Models trained exclusively on static historical datasets cannot sense present-day search demand, shifting macroeconomic conditions, or recent industry news. Purely tabular pipelines also overlook physical geography, even though street-level proximity to competing businesses strongly influences offline and hybrid ventures. Moreover, many prior systems emit a single binary or status label without multi-dimensional diagnostics, lack transparent data provenance distinguishing measured facts from model estimates, and offer limited support for regional economic sizing, financial planning, and strategic decision-making.</p>
<p>Motivated by these gaps, this work introduces Vision2Venture, a full-stack decision-support platform engineered to separate verified external evidence from model-driven estimates. Before inference begins, a keyless-first grounding pipeline fetches Google Trends interest, World Bank macroeconomic indicators, Google News headlines, Wikipedia summaries, HERE/TomTom/OpenStreetMap places, and Y Combinator profiles. A rule-based Indian market engine anchors local catchment and unit-economics estimates in official MoSPI/NSO HCES 2023–24 household consumption shares [10], IBEF sector reports [11], and FEDAI exchange rates while tagging internal cost heuristics as <code>PLANNING ASSUMPTION</code>. Around this evidence layer, a six-model <code>scikit-learn</code> suite pairs a 20-feature soft-voting exit classifier with five multi-output regressors for risk, feasibility, investor readiness, market opportunity, and break-even horizon, complemented by a dual-mode geospatial and web competitor discovery engine. Deployed through a React/Vite nine-tab interface and a FastAPI orchestrator featuring TF-IDF keyword parsing, signal-constrained LLM synthesis, an AI co-founder chatbot, per-field source badges, and ReportLab PDF export, Vision2Venture transforms opaque screening into an auditable strategic workflow.</p>

<h1>II. Related Work and Data Foundations</h1>

<h2>A. Related Work</h2>
<p class="no-indent">Research on predicting startup outcomes falls into two primary groups. The first group treats venture evaluation as supervised classification over company profiles, typically employing tree-based or gradient-boosted models trained on Crunchbase-derived records [2], [3]. Dellermann et al. [4] extended structured attributes with expert rules and textual descriptions in a hybrid intelligence framework. The second group applies unsupervised clustering prior to neural classification; for instance, Misra et al. [5] replaced Euclidean distance in <i>k</i>-means with a radial-basis-function kernel and trained a multilayer artificial neural network on Crunchbase records across four statuses: <i>Operating</i>, <i>Acquired</i>, <i>Closed</i>, and <i>IPO</i>.</p>
<p>Both streams relied on static historical snapshots and therefore could not incorporate live search interest, regional consumer spending, or street-level competitors. Furthermore, four-way status splits are heavily skewed toward still-operating firms, allowing models to achieve high headline accuracy without resolving whether invested capital was returned or lost. Accordingly, the proposed framework retains a tree-ensemble core trained strictly on firms with resolved outcomes, and surrounds it with live public signals, Indian benchmarks, and explicit provenance tracking.</p>

<h2>B. Data Corpus</h2>
<p class="no-indent">Table I summarizes all datasets, official releases, and live services integrated into the platform. Because only the Crunchbase dataset records terminal venture outcomes, it serves exclusively for ground-truth classification. Retaining only resolved enterprises (acquired or closed) yields 923 records coded <i>y</i> = 1 for acquired and <i>y</i> = 0 for closed, excluding still-operating firms to align the prediction target directly with capital return versus closure.</p>

<div class="table-caption">Table I. Datasets, Official Reports, and Live Services</div>
<table>
  <thead>
    <tr><th style="width:25%;">Source</th><th style="width:28%;">Scale</th><th style="width:47%;">Role in the Platform</th></tr>
  </thead>
  <tbody>
    <tr><td>Crunchbase exits</td><td>923 firms (597 acquired, 326 closed); 49 attributes</td><td>Trains and tests the success classifier; calibrates risk, feasibility, and investor models</td></tr>
    <tr><td>Unicorn companies</td><td>1,037 firms; 13 attributes</td><td>Calibrates market and financial regressors</td></tr>
    <tr><td>Indian startup funding</td><td>3,044 deals; 10 attributes</td><td>Sector and city funding benchmarks</td></tr>
    <tr><td>Y Combinator corpus</td><td>5,997 firms (19,981 CSV rows); 23 attributes</td><td>Knowledge base for online competitors</td></tr>
    <tr><td>MoSPI HCES, IBEF, FEDAI</td><td>2023–24 official releases</td><td>Household spending shares, sector size/growth, exchange rates</td></tr>
    <tr><td>Live public services</td><td>Seven services</td><td>Trends, macro data, news, encyclopedia, places, web search</td></tr>
  </tbody>
</table>

<h2>C. Preprocessing and Feature Engineering</h2>
<p class="no-indent">Real venture tables contain missing entries, skewed capital distributions, and heterogeneous schemas. Missing numerical fields receive conservative default values, while nominal sector (AI, Climate, Crypto, Ecommerce, Fintech, Health, and SaaS), investor type (venture capital or angel), and top-500 founder indicators are label-encoded. Ten operational efficiency ratios—such as revenue per unit of burn and burn per team member—are then synthesized, with per-sector capital scale derived solely from training totals to prevent train–serve skew. All 20 features listed in Table II are standardized via <code>StandardScaler</code> [6].</p>

<div class="table-caption">Table II. The 20-Dimensional Feature Space</div>
<table>
  <thead>
    <tr><th style="width:26%;">Group</th><th style="width:74%;">Features</th></tr>
  </thead>
  <tbody>
    <tr><td>Core inputs (7)</td><td><code>funding_rounds</code>, <code>founder_experience_years</code>, <code>team_size</code>, <code>market_size_billion</code>, <code>product_traction_users</code>, <code>burn_rate_million</code>, <code>revenue_million</code></td></tr>
    <tr><td>Encoded categoricals (3)</td><td><code>sector_encoded</code> (seven sectors), <code>investor_encoded</code>, <code>founder_encoded</code></td></tr>
    <tr><td>Efficiency and scale ratios (10)</td><td><code>funding_efficiency</code>, <code>revenue_per_user</code>, <code>burn_ratio</code>, <code>traction_per_team</code>, <code>market_capture_ratio</code>, <code>experience_x_rounds</code>, <code>burn_per_team</code>, <code>funding_per_round</code>, <code>revenue_efficiency</code>, <code>market_per_employee</code></td></tr>
  </tbody>
</table>

<h1>III. System Architecture</h1>
<p class="no-indent">Fig. 1 illustrates the end-to-end organization and execution workflow of Vision2Venture. One design invariant governs the architecture: collected public evidence, learned model scores, rule-based financial estimates, and language-model narratives remain strictly separated and explicitly tagged.</p>

<div class="fig-box span-all">
  {fig1}
  <div class="fig-caption"><b>Fig. 1.</b> System architecture and execution workflow of the Vision2Venture platform from user submission to source-labelled outputs.</div>
</div>

<h2>A. Orchestration and Provenance</h2>
<p class="no-indent">The client interface is built with React 18 and Vite. Users authenticate via JWT accounts, Google OAuth, or email one-time codes, submit venture parameters, and inspect results across a nine-tab dashboard (<i>Overview, Market, Competitors, Technology, Business Model, Financial, Risk, Roadmap,</i> and <i>Report</i>) featuring a Leaflet competitor map, Chart.js visualizations, and an AI co-founder chatbot. On the server, FastAPI persists records in MySQL (local or Aiven Cloud), executes the analysis asynchronously with client polling, and compiles multi-page PDF reports via ReportLab.</p>
<p>Every API field carries a source tag rendered as a UI badge (<i>Real Data</i>, <i>AI-Grounded</i>, <i>Benchmark</i>, or <i>Fallback</i>). When an external signal is unavailable or rate-limited, dependent metrics remain <code>null</code> and the interface flags the estimate as unavailable rather than substituting fabricated constants.</p>

<h2>B. Language Parsing and Live Grounding</h2>
<p class="no-indent">Upon submission, a custom TF-IDF natural-language parser extracts unigram and bigram domain keywords using stop-word filtering and industry domain boosting, routing the venture to an <i>online</i>, <i>offline</i>, or <i>hybrid</i> path. Before machine learning or language-model execution, asynchronous collectors fetch keyword momentum from Google Trends, national GDP, population, and Internet penetration from the World Bank, sector headlines from Google News, and competitor summaries from Wikipedia. Rate-limited or unavailable sources return clearly labelled baselines. Genuinely live responses are cached on disk for repeatability, whereas failed calls are never cached so subsequent runs can recover real data.</p>

<h2>C. Geospatial and Web Competitor Discovery</h2>
<p class="no-indent">For <i>offline</i> and <i>hybrid</i> ventures, the system geocodes the target address and queries HERE Discover, TomTom Search, and OpenStreetMap via the Overpass API [7] (prioritizing commercial POIs over crowd-sourced entries as HERE &gt; TomTom &gt; OSM) within a user-specified radius <i>R</i> &#8712; [1, 50] km. Geodesic distance <i>d</i> from the venture (&phi;<sub>0</sub>, &lambda;<sub>0</sub>) to candidate (&phi;<sub><i>j</i></sub>, &lambda;<sub><i>j</i></sub>) is computed via the spherical Haversine formula:</p>

<div class="eq-row">
  <div class="eq-body"><i>a</i> = sin<sup>2</sup>(&Delta;&phi;/2) + cos &phi;<sub>0</sub> &middot; cos &phi;<sub><i>j</i></sub> &middot; sin<sup>2</sup>(&Delta;&lambda;/2),</div>
  <div class="eq-num">(1)</div>
</div>
<div class="eq-row">
  <div class="eq-body"><i>d</i> = 2<i>R</i><sub>earth</sub> &middot; arcsin(&radic;<i>a</i>),</div>
  <div class="eq-num">(2)</div>
</div>

<p class="no-indent">where <i>R</i><sub>earth</sub> denotes Earth's radius. Candidates beyond <i>R</i> are discarded, and cross-provider duplicates sharing a normalized business name within a 3-decimal coordinate grid (~110 m) are merged into a canonical profile with multi-source provenance. For <i>online</i> ventures, live web search (DuckDuckGo, Tavily, or Brave) is combined with Y Combinator corpus matching and Wikipedia enrichment.</p>

<h2>D. Soft-Voting Success Classifier</h2>
<p class="no-indent">The viability classifier averages predicted probabilities from two complementary tree ensembles. Gradient-boosted decision trees (GBDT) [8] construct an additive sequence:</p>
<div class="eq-row">
  <div class="eq-body"><i>F<sub>m</sub></i>(<i>x</i>) = <i>F</i><sub><i>m</i>&minus;1</sub>(<i>x</i>) + &gamma;<sub><i>m</i></sub><i>h<sub>m</sub></i>(<i>x</i>),</div>
  <div class="eq-num">(3)</div>
</div>
<p class="no-indent">where each shallow tree <i>h<sub>m</sub></i> fits the negative gradient of logistic loss on residual errors. Random forests (RF) [9] average decorrelated bootstrap trees splitting on Gini impurity:</p>
<div class="eq-row">
  <div class="eq-body"><i>I<sub>G</sub></i> = 1 &minus; &Sigma;<sub><i>c</i>&#8712;{0,1}</sub> <i>p<sub>c</sub></i><sup>2</sup>.</div>
  <div class="eq-num">(4)</div>
</div>
<p class="no-indent">The ensemble emits an equal-weight soft-voting probability:</p>
<div class="eq-row">
  <div class="eq-body"><i>P</i>(<i>y</i> = 1 | <i>x</i>) = 0.50<i>P</i><sub>GB</sub>(<i>y</i> = 1 | <i>x</i>) + 0.50<i>P</i><sub>RF</sub>(<i>y</i> = 1 | <i>x</i>).</div>
  <div class="eq-num">(5)</div>
</div>
<p class="no-indent">Ventures reaching <i>P</i>(<i>y</i> = 1 | <i>x</i>) &#8805; 0.50 are classified as likely acquired (120 GBDT trees, depth 4, learning rate 0.08; 120 RF trees, depth 5).</p>

<h2>E. Multi-Output Regressors and Indian Financial Engine</h2>
<p class="no-indent">Five parallel <code>MultiOutputRegressor</code> models built on gradient-boosted regressors (100 trees, depth 3) quantify risk (technical, market, competition, financial, operational), feasibility (market, technical, financial, innovation), investor readiness (scalability, innovation, business model, market fit), market opportunity, and financial projections (revenue ratio, cost ratio, ROI, profit margin, break-even months). In the training pipeline, risk, feasibility, and investor regressors fit observed Crunchbase milestone and survival indicators, whereas market and financial regressors calibrate against Unicorn and sector benchmarks; because pre-revenue ventures lack measured ground truth, Section IV validates them directionally. An overall score combines feasibility <i>F</i>, market <i>M</i>, investor readiness <i>I</i>, and risk <i>R</i>:</p>
<div class="eq-row">
  <div class="eq-body"><i>S</i> = 0.30<i>F</i> + 0.30<i>M</i> + 0.25<i>I</i> + 0.15(100 &minus; <i>R</i>).</div>
  <div class="eq-num">(6)</div>
</div>
<p class="no-indent">For Indian deployments, catchment sizing and unit economics incorporate state-level monthly per-capita expenditure from MoSPI HCES 2023–24 [10], sector benchmarks from IBEF [11], and FEDAI exchange rates, tagging internal cost heuristics as <code>PLANNING ASSUMPTION</code>.</p>

<h2>F. Language-Model Synthesis</h2>
<p class="no-indent">Narrative sections (market commentary, SWOT analysis, business model canvas, and roadmap) are generated by NVIDIA-hosted endpoints as primary with Groq (<code>qwen/qwen3.8-27b</code>) as failover. Prompts are restricted to collected live signals at low temperature (0.3) to curb hallucination, falling back to labelled templates when unreachable. The AI co-founder chatbot reads the persisted analysis to keep follow-up answers grounded in the venture's metrics.</p>

<h1>IV. Experimental Results and Discussion</h1>
<p class="no-indent">All experiments were executed in Python 3.11 with <code>scikit-learn</code>, <code>pandas</code>, and <code>NumPy</code> via the reproducible <code>evaluate_models.py</code> benchmark.</p>

<h2>A. Success Classification</h2>
<p class="no-indent">The classifier was evaluated on a stratified 20% hold-out split (<i>n</i> = 185) and five-fold cross-validation across all 923 labelled firms. Table III reports the classification metrics, Fig. 2 compares accuracy against both the full-dataset majority baseline (64.68%, <i>N</i> = 923) and the hold-out majority share (64.86%, <i>n</i> = 185), and Fig. 3 presents the hold-out confusion matrix.</p>

<div class="table-caption">Table III. Success Classifier Performance on 923 Labelled Firms</div>
<table>
  <thead>
    <tr><th style="width:65%;">Metric</th><th style="width:35%;">Value</th></tr>
  </thead>
  <tbody>
    <tr><td>Hold-out accuracy (<i>n</i> = 185)</td><td>77.30%</td></tr>
    <tr><td>Five-fold CV accuracy (<i>N</i> = 923)</td><td>75.95% &#177; 3.32%</td></tr>
    <tr><td>Precision (acquired class)</td><td>79.55%</td></tr>
    <tr><td>Recall (acquired class)</td><td>87.50%</td></tr>
    <tr><td>F1-score (acquired class)</td><td>0.833</td></tr>
    <tr><td>ROC-AUC</td><td>0.840</td></tr>
    <tr><td>Dataset majority-class baseline (<i>N</i> = 923)</td><td>64.68%</td></tr>
  </tbody>
</table>

<div class="fig-box narrow">
  {fig2}
  <div class="fig-caption"><b>Fig. 2.</b> Classifier accuracy across hold-out (<i>n</i> = 185) and five-fold CV (<i>N</i> = 923) protocols compared against majority-class baselines.</div>
</div>

<div class="fig-box narrow">
  {fig3}
  <div class="fig-caption"><b>Fig. 3.</b> Hold-out confusion matrix heatmap (<i>n</i> = 185) showing predicted versus actual terminal outcomes.</div>
</div>

<p>On unseen hold-out records, the ensemble reaches 77.30% accuracy (+12.44 percentage points above the 64.86% hold-out majority share) with an ROC-AUC of 0.840, indicating reliable ranking separability. While recall for acquired firms is high (87.50%), closed-class precision and recall are lower (0.72 and 0.58, with 27 of 65 closed firms predicted as acquired), reflecting the 65/35 class imbalance. Practically, an acquisition prediction should be interpreted as a relative ranking signal rather than a guarantee of profitability or financial return. As summarized in Table IV, four-status evaluations that include still-operating firms [5] address a fundamentally different task and are not directly comparable.</p>

<div class="table-caption">Table IV. Scope Comparison with Prior Work</div>
<table>
  <thead>
    <tr><th style="width:26%;">Approach</th><th style="width:39%;">Target Formulation</th><th style="width:35%;">Reported Accuracy</th></tr>
  </thead>
  <tbody>
    <tr><td>Majority baseline</td><td>Two classes, resolved exits (<i>N</i> = 923)</td><td>64.68%</td></tr>
    <tr><td>Misra et al. [5]</td><td>Four statuses incl. <i>Operating</i></td><td>Different task; not comparable</td></tr>
    <tr><td>Vision2Venture</td><td>Two classes, resolved exits (<i>n</i> = 185)</td><td>77.30% (AUC 0.840)</td></tr>
  </tbody>
</table>

<h2>B. Behavioural Validation of the Regressors</h2>
<p class="no-indent">Because pre-revenue ventures lack independent ground-truth labels for multi-dimensional scoring, the continuous regressors are evaluated through a directional sanity check comparing two contrasting example profiles: a well-funded logistics-analytics SaaS venture and a small undifferentiated retail shop (Fig. 4). All four directional checks pass, confirming higher feasibility (83.3 vs. 64.4), investor readiness (70.4 vs. 65.0), and market opportunity (75.2 vs. 65.0) alongside lower overall risk (40.3 vs. 52.1) for the stronger profile. This check verifies input responsiveness rather than calibrated real-world accuracy.</p>

<div class="fig-box narrow">
  {fig4}
  <div class="fig-caption"><b>Fig. 4.</b> Directional sanity check comparing strong versus weak example venture profiles across four scored dimensions.</div>
</div>

<h2>C. Feature Importance</h2>
<p class="no-indent">Fig. 5 summarizes approximate mean decrease in Gini impurity across the classifier's 20-feature space. Engineered efficiency ratios—<code>revenue_efficiency</code> (~20%), <code>experience_x_rounds</code> (~15%), <code>funding_efficiency</code> (~12%), and <code>traction_per_team</code> (~9%)—dominate model splits, whereas raw <code>funding_rounds</code> contributes roughly 1%. These values describe internal tree-split reliance rather than causal drivers of venture survival.</p>

<div class="fig-box narrow">
  {fig5}
  <div class="fig-caption"><b>Fig. 5.</b> Approximate impurity-based feature importance across leading classifier inputs (descriptive of model splits, not causal).</div>
</div>

<h2>D. Reproducibility and Limitations</h2>
<p class="no-indent">Selective caching of live responses and low-temperature LLM prompting support repeatable runs, yet several limitations remain. Only the binary exit classifier is validated against real terminal outcomes; market and financial projections for pre-revenue ideas remain template-based estimates. In <code>evaluate_models.py</code>, <code>StandardScaler</code> is fit across all 923 records prior to splitting, introducing a minor preprocessing leakage caveat. Training data reflect resolved historical firms that may differ from newly submitted concepts, and conservative missing-value defaults introduce ratio uncertainty. External services such as Google Trends may be rate-limited on cloud hosts, triggering labelled fallbacks. Finally, competitor identities and coordinates are real, whereas qualitative strengths are LLM-inferred, and the 0.50 threshold favors acquired-class recall over closed-class recall.</p>

<h1>V. Conclusion and Future Work</h1>
<p class="no-indent">This work presented Vision2Venture, a business intelligence and startup strategy platform that separates verifiable external evidence from analytical estimates. By integrating a 20-feature soft-voting ensemble (77.30% hold-out accuracy, 0.840 ROC-AUC on resolved Crunchbase exits), five directionally validated multi-output regressors, Haversine-based geospatial competitor discovery, MoSPI/IBEF Indian market sizing, and live public signals with per-field provenance badges, the platform delivers an inspectable and transparent screening workflow.</p>
<p>Future work will focus on three directions: collecting longitudinal startup outcomes to calibrate continuous risk and feasibility regressors against real-world performance, applying class weighting or SMOTE resampling to improve minority closed-class recall, and replacing LLM-inferred competitor attributes with retrieval-augmented extraction from verified customer reviews.</p>

<h1>References</h1>
<div class="refs">
<ol>
  <li>C. Mason and R. Brown, “Entrepreneurial ecosystems and growth-oriented entrepreneurship,” OECD LEED Programme, The Hague, Netherlands, 2013.</li>
  <li>K. Żbikowski and P. Antosiuk, “A machine learning, bias-free approach for predicting business success using Crunchbase data,” <i>Inf. Process. Manage.</i>, vol. 58, no. 4, Art. no. 102555, 2021.</li>
  <li>G. Xiang, Z. Zheng, M. Wen, J. Hong, C. Rose, and C. Liu, “A supervised approach to predict company acquisition with factual and topic features using profiles and news articles on TechCrunch,” in <i>Proc. Sixth Int. AAAI Conf. Weblogs and Social Media (ICWSM)</i>, 2012, pp. 607–610, doi: 10.1609/icwsm.v6i1.14306.</li>
  <li>D. Dellermann, N. Lipusch, P. A. Ebel, K. M. Popp, and J. M. Leimeister, “Finding the unicorn: Predicting early stage startup success through a hybrid intelligence method,” in <i>Proc. 38th Int. Conf. Information Systems (ICIS)</i>, Seoul, South Korea, 2017.</li>
  <li>A. K. Misra, D. S. Jat, and D. K. Mishra, “Startup success and failure prediction algorithm using k-means clustering and artificial neural network,” in <i>Proc. 2023 Int. Conf. Emerging Trends in Networks and Computer Communications (ETNCC)</i>, Windhoek, Namibia, 2023, pp. 190–195, doi: 10.1109/ETNCC59188.2023.10284936.</li>
  <li>F. Pedregosa et al., “Scikit-learn: Machine learning in Python,” <i>J. Mach. Learn. Res.</i>, vol. 12, pp. 2825–2830, 2011.</li>
  <li>M. Haklay and P. Weber, “OpenStreetMap: User-generated street maps,” <i>IEEE Pervasive Comput.</i>, vol. 7, no. 4, pp. 12–18, 2008.</li>
  <li>J. H. Friedman, “Greedy function approximation: A gradient boosting machine,” <i>Ann. Statist.</i>, vol. 29, no. 5, pp. 1189–1232, 2001.</li>
  <li>L. Breiman, “Random forests,” <i>Mach. Learn.</i>, vol. 45, no. 1, pp. 5–32, 2001.</li>
  <li>Ministry of Statistics and Programme Implementation (MoSPI), <i>Household Consumption Expenditure Survey 2023–24: Factsheet</i>, Government of India, 2024.</li>
  <li>India Brand Equity Foundation (IBEF), “Archived state and sector report.” [Online]. Available: https://www.ibef.org/archives</li>
</ol>
</div>

</div>
</body>
</html>
"""

HTML_PATH.write_text(html, encoding="utf-8")

edge_exe = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
cmd = [
    edge_exe,
    "--headless",
    "--disable-gpu",
    "--no-pdf-header-footer",
    "--run-all-compositor-stages-before-draw",
    f"--print-to-pdf={PDF_PATH}",
    HTML_PATH.as_uri(),
]
res = subprocess.run(cmd, capture_output=True, text=True)
print("Edge exit code:", res.returncode)
print("Generated:", PDF_PATH, PDF_PATH.stat().st_size, "bytes")
