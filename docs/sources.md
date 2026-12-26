

This document catalogs the empirical data sources, regulatory standards, clinical benchmarks, and stochastic modeling choices that parameterize the Shadow AI Governance research framework (DUMAR trust layer and 10,000-trial Monte Carlo ROSI simulation). 

 

 # Data Sources, Empirical Parameters & Methodological Justification

This document catalogs the empirical data sources, regulatory standards, clinical benchmarks, and stochastic modeling choices that parameterize the Shadow AI Governance research framework (DUMAR trust layer and 10,000-trial Monte Carlo ROSI simulation). It explains where each parameter originates, why healthcare cyber incidents carry disproportionate financial risk, how Shadow AI exacerbates containment lifecycles, and which statutory frameworks govern hospital liability.

---

## 1. Cyber Breach Severity, Shadow AI Surcharges & Statutory Ceilings

1. **IBM Security & Ponemon Institute — Cost of a Data Breach Report**
   - **URL:** [https://www.ibm.com/reports/data-breach](https://www.ibm.com/reports/data-breach)
   - **Parameters Provided:**
     - Baseline Healthcare Breach Cost ($C_{\text{base}}$): $7.42M global average (mode).
     - Containment Lifecycle: 279 days mean time to identify and contain a healthcare breach.
   - **Modeling Implementation:** Modeled as a Log-Normal distribution parameterized directly from the true mode and a 90% interval (5th–95th percentile span of $3.29\sigma$):
     - Formula: $\sigma = \frac{\ln(p95) - \ln(p5)}{3.29}$, $\mu = \ln(\text{mode}) + \sigma^2$.
     - Bounds: Min (p5) = $6.64M, Mode = $7.42M, Max (p95) = $10.93M (drawn per archetype from `archetype_distributions.csv`).

2. **IBM Think / Security Intelligence — Shadow AI Has Reached the SOC**
   - **URL:** [https://www.ibm.com/think/insights/shadow-ai-has-reached-soc-security-teams-blind-spots](https://www.ibm.com/think/insights/shadow-ai-has-reached-soc-security-teams-blind-spots)
   - **Parameters Provided:**
     - Shadow AI Surcharge ($\Delta C_{\text{shadow}}$): +$670,000 mean remediation/investigation premium.
     - Governance Gap: 97% of AI-breach-impacted organizations lacked automated egress controls; 20%–43% of enterprise incidents involved unapproved AI tools.
   - **Modeling Implementation:** Modeled as a Triangular distribution (Min: $400,000, Mode: $670,000, Max: $1,100,000).

3. **HHS Office for Civil Rights / Federal Register — 45 CFR Part 102 (§ 102.3)**
   - **URL:** [https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-A/part-102/section-102.3](https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-A/part-102/section-102.3)
   - **Parameters Provided:**
     - Maximum Statutory Penalty Ceiling ($\text{Cap}_{\text{OCR}}$): $2,192,204 annual civil monetary penalty cap for Tier 4 "Willful Neglect" violations per category.
   - **Modeling Implementation:** Excluded from the Base Case (operational severity only) to avoid overstating average expected fines, and toggled on only in the Regulatory Ceiling scenario as a worst-case statutory upper bound.

4. **Electronic Code of Federal Regulations — HIPAA Privacy Rule (45 CFR § 164.502(e))**
   - **URL:** [https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-E/section-164.502](https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-E/section-164.502)
   - **Legal Basis:** Transmitting unredacted PHI to external commercial LLM APIs without an executed Business Associate Agreement (BAA) constitutes a direct HIPAA violation.

---

## 2. Hospital Archetypes & Incident Frequency Calibration

5. **American Hospital Association (AHA) — Fast Facts on U.S. Hospitals, 2026 (Macro Context Only)**
   - **URL:** [https://www.aha.org/statistics/fast-facts-us-hospitals](https://www.aha.org/statistics/fast-facts-us-hospitals)
   - **PDF:** [https://www.aha.org/system/files/media/file/2026/02/Fast-Facts-on-US-Hospitals-2026.pdf](https://www.aha.org/system/files/media/file/2026/02/Fast-Facts-on-US-Hospitals-2026.pdf) *(full AHA Hospital Statistics database/tables require license or account access; do not use SHSMD as the primary source)*
   - **National Hospital Context:** 6,100 total U.S. hospitals; 5,121 community hospitals (2,984 nongovernment not-for-profit, 1,224 investor-owned, 913 state/local government); 3,567 community hospitals in a system; 907,216 total staffed beds (775,297 in community hospitals); 35,658,583 total admissions (1,797 rural and 3,324 urban community hospitals).
   - **Archetype Stratification ($N_{\text{staff}}$):** Modeler-defined simulation archetypes in `static_calc.py` and `distributions.py` (Triangular distributions; not AHA-reported averages):
     - Community Hospital: Mode = 500 total staff (~80–100 beds; 85 active shadow AI users at 17% adoption).
     - Regional Hospital: Mode = 3,500 total staff (~350 beds; 595 active shadow AI users at 17% adoption).
     - Academic Medical Center: Mode = 14,000 total staff (~1,100 beds; 2,380 active shadow AI users at 17% adoption).

6. **U.S. Department of Health and Human Services, Office for Civil Rights (OCR) — Breach Reporting Portal**
   - **URL:** [https://ocrportal.hhs.gov/ocr/breach/breach_report.jsf](https://ocrportal.hhs.gov/ocr/breach/breach_report.jsf)
   - **Local Frozen Snapshot:** `data/raw/breach_report.xls` (exported September 2026).
   - **Baseline Incident Context:** 753 active U.S. HIPAA breach investigations affecting ≥500 individuals submitted between 2023-10-12 and 2026-09-21 (including 578 Healthcare Provider records; median 6,242 individuals affected, P25 = 1,276, P75 = 29,495, P90 = 102,126, sample mean 79,462, max 4,115,802).

7. **Cyentia Institute — Information Risk Insights Study (IRIS)**
   - **URL:** [https://www.cyentia.com/iris/](https://www.cyentia.com/iris/)
   - **Role in Study:** External baseline comparison (`7.5e-6`) for breach-event probability.
   - **Modeling Implementation (see Methods for full derivation):**
     - Replaced earlier uncalibrated placeholder (`0.008` / `0.8%`) with an explicit Beta-PERT conversion prior for `p(breach | PHI)`: Min = `1.0e-5`, Mode = `5.0e-5`, Max = `1.0e-4`.
     - Expected Annual Loss (ALE) uses uncapped Poisson expected frequency (`ALE = λ × severity`, where `λ = annual PHI prompts × p(breach | PHI)`) rather than capping annual loss at a single breach (`1 - e^-λ`).
     - Probability of ≥1 reportable breach per year (`P(≥1) = 1 - e^-λ`) is reported separately for risk communication only.

---

## 3. Workforce Behavior, Labor Cost & Latency Scenarios

8. **Wolters Kluwer Health & AMA — Clinician Generative AI Adoption**
   - **Wolters Kluwer (2024 Survey):** [https://www.wolterskluwer.com/en/news/gen-ai-clincian-survey-press-release](https://www.wolterskluwer.com/en/news/gen-ai-clincian-survey-press-release)
     - Establishes the early policy and governance gap (no organizational GenAI guidelines or unawareness of policies) alongside initial clinician sentiment on time savings and clinical use cases.
   - **Wolters Kluwer (2026 Future Ready Healthcare Survey):** [https://www.wolterskluwer.com/en/know/future-ready-healthcare/key-survey-findings/from-experimentation-to-embedded-infrastructure](https://www.wolterskluwer.com/en/know/future-ready-healthcare/key-survey-findings/from-experimentation-to-embedded-infrastructure)
     - Tracks the shift from experimentation to routine daily clinical use, along with ongoing concerns regarding trust, hallucinations, and deskilling.
   - **AMA (2026 Physician Survey on Augmented Intelligence):** [https://www.ama-assn.org/practice-management/digital-health/physician-survey-augmented-intelligence](https://www.ama-assn.org/practice-management/digital-health/physician-survey-augmented-intelligence)
     - Provides the official web overview of the 2026 national physician AI adoption, perception, and workflow-impact study.
   - **AMA (2026 Report PDF):** [https://www.ama-assn.org/system/files/physician-ai-sentiment-report.pdf](https://www.ama-assn.org/system/files/physician-ai-sentiment-report.pdf)
     - Primary underlying survey report containing the full methodology, breakdown tables, and charts.
   - **Direct Adoption (`U_direct`):** Modeled as a Beta-PERT distribution (`Min: 10%`, `Mode: 17%`, `Max: 45%`) reflecting routine clinical usage of unapproved generative AI (see Methods for full parameterization).

9. **Microsoft & LinkedIn — Work Trend Index Annual Report (2024)**
   - **URL:** [https://www.microsoft.com/en-us/worklab/work-trend-index/](https://www.microsoft.com/en-us/worklab/work-trend-index/)
   - **Behavioral Vector (Cross-Industry):** Global knowledge-worker benchmark reporting 75% use AI at work and 78% of AI users bring their own AI tools (BYOAI).
   - **Scope Note:** General enterprise benchmark (not healthcare-specific); hospital clinician adoption in the simulation is anchored separately in Reference #8 (Wolters Kluwer Health & AMA).

10. **LayerX Security — Enterprise AI & SaaS Data Security Report (2025)**
    - **URL:** [https://go.layerxsecurity.com/the-layerx-enterprise-ai-saas-data-security-report-2025](https://go.layerxsecurity.com/the-layerx-enterprise-ai-saas-data-security-report-2025)
    - **Behavioral Vector (Cross-Industry):** Browser-egress benchmark reporting 77% of employees paste data into GenAI prompts, with 82% of those pastes occurring via personal/unmanaged accounts (motivating DUMAR's inline/client-side egress intercept architecture).
    - **Scope Note:** General enterprise benchmark (not healthcare-specific).

11. **U.S. Bureau of Labor Statistics (BLS) — Occupational Employment and Wage Statistics (OEWS)**
    - **URL:** [https://www.bls.gov/oes/](https://www.bls.gov/oes/)
    - **Role in Study:** National hourly wage medians used to construct the blended clinical base wage (May 2025 medians: Physicians & Surgeons `$132.66/hr`; Registered Nurses `$46.90/hr`).

12. **U.S. Bureau of Labor Statistics (BLS) — Employer Costs for Employee Compensation (ECEC)**
    - **URL:** [https://www.bls.gov/ecec/](https://www.bls.gov/ecec/)
    - **Role in Study:** Private-industry benefits-loading multiplier (Sept. 2026: `1.4287x`) converting raw wages into fully loaded clinical opportunity costs.
    - **Canonical Model Rate:** Locked at **`$95.00/hr`** in `static_calc.py` and `distributions.py` (midpoint of a 1:4 ratio `$91.51/hr` and 1:3 ratio `$97.64/hr` fully loaded).
    - **Modeling Implementation (see Methods in manuscript):**
      - Base Case (Production Inline Target): `0.080 s` (80 ms) per prompt.
      - Latency Stress Test (Empirical Kaggle T4): `17.37 s/note` average single-GPU unoptimized batch latency.
      - TCO Accounting: Year 1 TCO = `license + one-time deploy + latency drag`; 3-Year Amortized Annual TCO = `(license + deploy) / 3 + latency drag`.

---

## 4. Clinical NLP Datasets & Empirical Trust Layer Benchmarks

13. **ASQ-PHI (Training & In-Domain Benchmark)**
    - **Citation:** Weatherhead, Golovko & McCaffrey (2026), *ASQ-PHI: An Adversarial Synthetic Data Benchmark for Clinical De-Identification and Search Utility*, *Data in Brief*, 65, 112586. [https://doi.org/10.1016/j.dib.2026.112586](https://doi.org/10.1016/j.dib.2026.112586)
    - **Composition:** 1,051 clinical prompts (832 PHI-positive, 219 adversarial hard negatives); 2,973 HIPAA Safe Harbor entities (Name, Location, Date, Contact, ID).
    - **Splits:** 70% train (735), 15% validation (158), 15% test (158).

14. **Multi-Domain Out-of-Domain Evaluation (DUMAR Upgraded Pipeline)**
    - **A. PMC-Patients (Biomedical Case Summaries)**
      - **Citation:** Zhao, Z., Jin, Q., Chen, F., Peng, T., & Yu, S. (2023). *A large-scale dataset of patient summaries for retrieval-based clinical decision support systems*. *Scientific Data*, 10(1), 909.
      - **DOI URL:** [https://doi.org/10.1038/s41597-023-02814-8](https://doi.org/10.1038/s41597-023-02814-8)
      - **Dataset Scope:** 167,000+ patient summaries extracted from PubMed Central case reports under a CC BY-NC-SA 4.0 license.
      - **Exact Evidence & Parameters Provided (500-Note Test Slice):**
        - Evaluation Subset: 500 unseen clinical notes (`pmc_500_test.jsonl`).
        - 10.23% Entity-Level Breach Rate (89.77% recall proxy).
    - **B. MTSamples (Multi-Specialty Medical Transcriptions)**
      - **Primary Source:** MTSamples — Medical Transcription Sample Reports & Examples
      - **URL:** [https://www.mtsamples.com/](https://www.mtsamples.com/)
      - **Kaggle Mirror:** [https://www.kaggle.com/datasets/tboyle10/medicaltranscriptions](https://www.kaggle.com/datasets/tboyle10/medicaltranscriptions)
      - **Dataset Scope:** ~5,000 free-text sample medical transcription reports spanning 40 clinical specialties (e.g., Surgery, Consult - History and Phy., Cardiovascular / Pulmonary, Discharge Summary).
      - **Exact Evidence & Parameters Provided (500-Note Test Slice):**
        - Evaluation Subset: 500 unseen clinical notes (`mtsamples_500_test.jsonl`).
        - 7.03% Entity-Level Breach Rate (92.97% recall proxy).
    - **C. Combined Multi-Domain Summary & Monte Carlo Parameterization**
      - Combined Multi-Domain Total (1,000 unseen notes): 8.63% entity-level breach rate (91.37% recall proxy).
      - Average Evaluation Latency: 17.37 s/note (single-GPU Kaggle T4 stress-test benchmark).
      - **Methodological Modeling Choice:** Rather than freezing the miss rate as a constant, `distributions.py` samples it stochastically via Beta-PERT `[0.0703, 0.0863, 0.1023]`, bounded by the MTSamples (lower/easier) and PMC-Patients (upper/harder) out-of-domain breach rates, explicitly labeled as a first-order entity-level proxy for prompt-level breach reduction.

15. **Gartner Research — Market Guide for AI Gateways (2025)**
    - **Citation:** A. Humphreys, M. Bhat, K. Guttridge, S. Pasricha, and D. Seth, *Market Guide for AI Gateways*, Gartner, Inc., ID G00839683, Oct. 13, 2025.
    - **URL:** [https://www.gartner.com/en/documents/7051698](https://www.gartner.com/en/documents/7051698) *(full report accessed; subscription required for public access)*
    - **Role in Study:** Establishes industry consensus on AI gateways as a centralized control layer for API-driven AI governance, TRISM input/output guardrails, and data-leak prevention.

16. **Ojowa, Marques & Goncalves — Shadow AI in Organisations (2026)**
    - **Citation:** Ojowa, A., Marques, M., & Goncalves, A. (2026), *Shadow AI in Organisations: A Practical Framework for Detection, Risk Classification, and Governance*, Preprints.org, Feb. 28, 2026, doi: 10.20944/preprints202602.1924.v1 *(not peer-reviewed; CC BY 4.0)*.
    - **URL:** [https://www.preprints.org/manuscript/202602.1924](https://www.preprints.org/manuscript/202602.1924)
    - **Key Evidence:** 5-dimension risk taxonomy (Critical–Low tiers), 6-stage lifecycle (Discover–Improve), proportionate paths (Block, Replace, Regularise), multi-layer detection limits (TLS, BYOD, local models), and obligations-to-evidence / XAI audit logs (GDPR & EU AI Act).
    - **Relevance:** Conceptual governance baseline that this study empirically tests—extending GDPR/EU AI Act framing to HIPAA, replacing blanket bans with inline DUMAR sanitization, and turning XAI-as-evidence into Breach Explanation Cards plus 10,000-trial ROSI.

---

## 5. Explicit Modeler Assumptions (Sensitivity-Tested)

- **Daily Clinician Prompt Volume ($Q_{\text{prompt}}$):** Bounded exploratory assumption (Triangular distribution centered on archetype modes; 250 clinical workdays/year).
- **Incidental PHI Prompt Density ($P_{\text{phi}}$):** Bounded Beta-PERT assumption informed by enterprise DLP unstructured text egress benchmarks.