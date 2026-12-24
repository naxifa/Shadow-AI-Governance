 Where We Got Our Numbers & Why They Matter

This document details the empirical data sources, regulatory standards, and clinical benchmarks that parameterize our research model. It explains where each parameter originates, why healthcare cyber incidents carry disproportionate financial risk, how "Shadow AI" exacerbates containment lifecycles, and which statutory frameworks govern hospital liability.

---

Data Sources, Empirical Parameters & Methodological Justification 

This document catalogs the empirical data sources, regulatory standards, clinical benchmarks, and stochastic modeling choices that parameterize the Shadow AI Governance research framework (DUMAR trust layer and 10,000-trial Monte Carlo ROSI simulation). 

 

1. Cyber Breach Severity, "Shadow AI" Surcharges & Statutory Ceilings 

1. IBM Security & Ponemon Institute — Cost of a Data Breach Report 

URL: https://www.ibm.com/reports/data-breach 

Parameters Provided: 

Baseline Healthcare Breach Cost (
𝐶base 
): $7.42M global average (mode). 

Containment Lifecycle: 279 days mean time to identify and contain a healthcare breach. 

Modeling Implementation: Modeled as a Log-Normal distribution parameterized directly from the true mode and a 90% interval (5th–95th percentile span of 
3.29𝜎 
): 

Formula: [Equation], 
𝜇=ln(mode)+𝜎2 
. 

Bounds: Min (p5) = $6.64M, Mode = $7.42M, Max (p95) = $10.93M (drawn per archetype from archetype_distributions.csv). 

2. IBM Think / Security Intelligence — Shadow AI Has Reached the SOC 

URL: https://www.ibm.com/think/insights/shadow-ai-has-reached-soc-security-teams-blind-spots 

Parameters Provided: 

Shadow AI Surcharge (
Δ𝐶shadow 
): +$670,000 mean remediation/investigation premium. 

Governance Gap: 97% of AI-breach-impacted organizations lacked automated egress controls; 20%–43% of enterprise incidents involved unapproved AI tools. 

Modeling Implementation: Modeled as a Triangular distribution (Min: $400,000, Mode: $670,000, Max: $1,100,000). 

3. HHS Office for Civil Rights / Federal Register — 45 CFR Part 102 (§ 102.3) 

URL: https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-A/part-102/section-102.3 

Parameters Provided: 

Maximum Statutory Penalty Ceiling (
CapOCR 
): $2,192,204 annual civil monetary penalty cap for Tier 4 "Willful Neglect" violations per category. 

Modeling Implementation: Excluded from the Base Case (operational severity only) to avoid overstating average expected fines, and toggled on only in the Regulatory Ceiling scenario as a worst-case statutory upper bound. 

4. Electronic Code of Federal Regulations — HIPAA Privacy Rule (45 CFR § 164.502(e)) 

URL: https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-E/section-164.502 

Legal Basis: Transmitting unredacted PHI to external commercial LLM APIs without an executed Business Associate Agreement (BAA) constitutes a direct HIPAA violation. 

 

2. Hospital Archetypes & Incident Frequency Calibration 

5. American Hospital Association (AHA) — Fast Facts on U.S. Hospitals, 2026 (Macro Context Only) 

URL: https://www.aha.org/statistics/fast-facts-us-hospitals (PDF: https://www.aha.org/system/files/media/file/2026/02/Fast-Facts-on-US-Hospitals-2026.pdf; full AHA Hospital Statistics database/tables require license or account access; do not use SHSMD as the primary source) 

National Hospital Context: 6,100 total U.S. hospitals; 5,121 community hospitals (2,984 nongovernment not-for-profit, 1,224 investor-owned, 913 state/local government); 3,567 community hospitals in a system; 907,216 total staffed beds (775,297 in community hospitals); 35,658,583 total admissions (1,797 rural and 3,324 urban community hospitals) 

Archetype Stratification ($N_{\text{staff}}$): Modeler-defined simulation archetypes in static_calc.py and distributions.py (Triangular distributions; not AHA-reported averages): 

Community Hospital: Mode = 500 total staff (~80–100 beds; 85 active shadow AI users at 17% adoption) 

Regional Hospital: Mode = 3,500 total staff (~350 beds; 595 active shadow AI users at 17% adoption) 

Academic Medical Center: Mode = 14,000 total staff (~1,100 beds; 2,380 active shadow AI users at 17% adoption) 

 
6. HHS Office for Civil Rights (OCR) — Breach Reporting Portal 

URL: https://ocrportal.hhs.gov/ocr/breach/breach_report.jsf 

Baseline Incident Context: ~700–750 major healthcare data breaches affecting 
≥500 
 individuals annually across U.S. covered entities and business associates. 

7. Cyentia Institute — Information Risk Insights Study (IRIS) & Conversion Prior 

URL: https://www.cyentia.com/iris/ 

Modeling Implementation (Updated): 

Replaced earlier uncalibrated placeholder (0.008 / 0.8%) with an explicit Beta-PERT conversion prior for the probability that a PHI-containing shadow AI prompt triggers a reportable breach: 

𝑝(breach∣PHI)
p
breach
PHI
 
: Min = 
1.0×10−5
1
.
0
×
10
−
5
 
, Mode = 
5.0×10−5
5
.
0
×
10
−
5
 
, Max = 
1.0×10−4
1
.
0
×
10
−
4
 
 (with Cyentia's 
7.5×10−6
7
.
5
×
10
−
6
 
 noted as an earlier baseline comparison). 

Expected Annual Loss (ALE): Uses uncapped Poisson expected frequency (
ALE=𝜆×severity
ALE
=
𝜆
×
severity
 
, where 
𝜆=annual PHI prompts×𝑝(breach∣PHI) 
) rather than capping annual loss at a single breach (
1−𝑒−𝜆 
). 

Probability of 
≥1
≥
1
 
 reportable breach per year (
𝑃(≥1)=1−𝑒−𝜆
P
≥
1
=
1
−
e
−
𝜆
 
) is reported separately for risk communication only. 

 

3. Workforce Behavior, Labor Cost & Latency Scenarios 

8. Wolters Kluwer Health & AMA — Clinician Generative AI Adoption 

Wolters Kluwer (2024 Survey): https://www.wolterskluwer.com/en/news/gen-ai-clincian-survey-press-release 

Wolters Kluwer (2026 Future Ready Healthcare Survey): https://www.wolterskluwer.com/en/know/future-ready-healthcare/key-survey-findings/from-experimentation-to-embedded-infrastructure 

AMA (2026 Physician Survey on Augmented Intelligence): https://www.ama-assn.org/practice-management/digital-health/physician-survey-augmented-intelligence 

AMA (2026 Report PDF): https://www.ama-assn.org/system/files/physician-ai-sentiment-report.pdf 

Direct Adoption (
𝑈direct
U
direct
 
): Modeled as a Beta-PERT distribution (Min: 10%, Mode: 17%, Max: 45%) reflecting routine clinical usage of unapproved generative AI. 

9. Microsoft & LinkedIn — Work Trend Index Annual Report 

URL: https://www.microsoft.com/en-us/worklab/work-trend-index/ 

Behavioral Vector: 78% BYOAI adoption; 82% of employees copy-paste internal text into browser AI interfaces, motivating the client-side/inline egress intercept architecture. 

10. U.S. Bureau of Labor Statistics (BLS) — OEWS & ECEC 

URLs: https://www.bls.gov/oes/ | https://www.bls.gov/ecec/ 

Blended Clinical Opportunity Cost (
𝑊clinical
W
clinical
 
): 

Canonical Script Value: $95.00/hr blended clinical opportunity cost is currently implemented in static_calc.py and distributions.py. 

(BLS Reference Check: 40% Physician [$125/hr] + 60% RN/APP [$45/hr] = $77.00/hr raw; multiplied by ~1.43x ECEC benefits loading = $110.11/hr fully loaded. Ensure code and paper tables cite the exact same rate consistently.) 

11. Evaluated Inference Latency Scenarios (
Δ𝑡filter
Δ
t
filter
 
) 

Base Case (Production Inline Target): 0.080 s (80 ms) per prompt. 

Latency Stress Test (Empirical Kaggle T4): 17.37 s/note measured average single-GPU unoptimized batch latency from the upgraded DUMAR evaluation. 

TCO Accounting: Separates Year 1 TCO (
license+one-time deploy+latency drag
license
+
one-time deploy
+
latency drag
 
) from 3-Year Amortized Annual TCO (
license+deploy3+latency drag
license
+
deploy
3
+
latency drag
 
). 

 

4. Clinical NLP Datasets & Empirical Trust Layer Benchmarks 

12. ASQ-PHI (Training & In-Domain Benchmark) 

Citation: Weatherhead, Golovko & McCaffrey (2026), ASQ-PHI: An Adversarial Synthetic Data Benchmark for Clinical De-Identification and Search Utility, Data in Brief, 65, 112586. https://doi.org/10.1016/j.dib.2026.112586 

Repositories: GitHub | Mendeley Data 

Composition: 1,051 clinical prompts (832 PHI-positive, 219 adversarial hard negatives); 2,973 HIPAA Safe Harbor entities (Name, Location, Date, Contact, ID). 

Splits: 70% train (735), 15% validation (158), 15% test (158). 

13. Multi-Domain Out-of-Domain Evaluation (DUMAR Upgraded Pipeline) 

A. PMC-Patients (Biomedical Case Summaries) 

Citation: Zhao, Z., Jin, Q., Chen, F., Peng, T., & Yu, S. (2023). A large-scale dataset of patient summaries for retrieval-based clinical decision support systems. Scientific Data, 10(1), 909. 

DOI URL: https://doi.org/10.1038/s41597-023-02814-8 

Repositories: PMC-Patients Homepage | GitHub | PubMed Central Full Text | Hugging Face | Figshare 

Dataset Scope: 167,000+ patient summaries extracted from PubMed Central case reports under a CC BY-NC-SA 4.0 license. 

Exact Evidence & Parameters Provided (500-Note Test Slice): 

Evaluation Subset: 500 unseen clinical notes (pmc_500_test.jsonl). 

10.23% Entity-Level Breach Rate (89.77% recall proxy). 

B. MTSamples (Multi-Specialty Medical Transcriptions) 

Primary Source: MTSamples — Medical Transcription Sample Reports & Examples 

URL: https://www.mtsamples.com/ 

Kaggle Mirror: Medical Transcriptions Dataset (tboyle10/medicaltranscriptions) 

Dataset Scope: ~5,000 free-text sample medical transcription reports spanning 40 clinical specialties (e.g., Surgery, Consult - History and Phy., Cardiovascular / Pulmonary, Discharge Summary). 

Exact Evidence & Parameters Provided (500-Note Test Slice): 

Evaluation Subset: 500 unseen clinical notes (mtsamples_500_test.jsonl). 

7.03% Entity-Level Breach Rate (92.97% recall proxy). 

C. Combined Multi-Domain Summary & Monte Carlo Parameterization 

Combined Multi-Domain Total (1,000 unseen notes): 8.63% entity-level breach rate (91.37% recall proxy). 

Average Evaluation Latency: 17.37 s/note (single-GPU Kaggle T4 stress-test benchmark). 

Methodological Modeling Choice: 

Rather than freezing the miss rate as a constant, distributions.py samples it stochastically via Beta-PERT [0.0703, 0.0863, 0.1023], bounded by the MTSamples (lower/easier) and PMC-Patients (upper/harder) out-of-domain breach rates, explicitly labeled as a first-order entity-level proxy for prompt-level breach reduction. 

14. Gartner Research — Market Guide for AI Gateways (2025) 

Citation: Humphreys, Bhat, Guttridge, Pasricha & Seth (2025), Market Guide for AI Gateways, Gartner Research, ID G00839683, Published October 13, 2025. 

URL: https://www.gartner.com/en/documents/7051698 (Subscription required; report title, publication date, and summary are publicly visible.) 

Exact Evidence & Parameters Provided: 

Enterprise Adoption & Growth Trajectory: 25% of software engineering teams building multi-model architectures utilized AI gateways in 2025, projected to expand to 70% by 2028. 

AI TRISM Governance Standard: Defines AI Gateways as a centralized control plane enforcing AI Trust, Risk, and Security Management (AI TRISM) via bidirectional request and response guardrails (automated sensitive data detection and redaction). 

Latency & Performance Vulnerability: Identifies gateway processing latency and performance drag as primary technical obstacles inhibiting enterprise deployment for real-time interactive workloads. 

Market Sizing & Deployment Paradigms: Assesses the 2025 AI Gateway market between $50M and $100M, detailing deployment trade-offs across on-premises, edge, cloud, and hybrid infrastructure. 

Relevance: Validates the inline bidirectional AI TRISM proxy architecture and identifies gateway latency as the primary operational barrier for real-time clinical workflows. 

15. Ojowa, Marques & Goncalves — Shadow AI in Organisations (2026)

Citation: Ojowa, A., Marques, M., & Goncalves, A. (2026), Shadow AI in Organisations: A Practical Framework for Detection, Risk Classification, and Governance, Preprints.org, Feb. 28, 2026, doi: 10.20944/preprints202602.1924.v1 (not peer-reviewed; CC BY 4.0)
URL: https://www.preprints.org/manuscript/202602.1924
Key Evidence: 5-dimension risk taxonomy (Critical–Low tiers), 6-stage lifecycle (Discover–Improve), proportionate paths (Block, Replace, Regularise), multi-layer detection limits (TLS, BYOD, local models), and obligations-to-evidence / XAI audit logs (GDPR & EU AI Act).
Relevance: Conceptual governance baseline that your thesis empirically tests—extending GDPR/EU AI Act framing to HIPAA, replacing blanket bans with inline DUMAR sanitization, and turning XAI-as-evidence into Breach Explanation Cards plus 10,000-trial ROSI.
 

5. Explicit Modeler Assumptions (Sensitivity-Tested) 

Daily Clinician Prompt Volume (
𝑄prompt
Q
prompt
 
): Bounded exploratory assumption (Triangular distribution centered on archetype modes; 250 clinical workdays/year). 

Incidental PHI Prompt Density (
𝑃phi
P
phi
 
): Bounded Beta-PERT assumption informed by enterprise DLP unstructured text egress benchmarks. Data Sources, Empirical Parameters & Methodological Justification 

This document catalogs the empirical data sources, regulatory standards, clinical benchmarks, and stochastic modeling choices that parameterize the Shadow AI Governance research framework (DUMAR trust layer and 10,000-trial Monte Carlo ROSI simulation). 

 

 