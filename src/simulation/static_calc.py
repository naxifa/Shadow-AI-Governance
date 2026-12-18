import math
import pandas as pd


def run_static_baseline(
    csv_path="data/parameters/archetype_distributions.csv",
    entity_miss_rate=0.0863,          # Locked DUMAR combined out-of-domain FN rate (10.23% PMC, 7.03% MTS)
    p_breach_given_phi=0.00005,       # Assumed per-PHI-prompt conversion rate (tested in sweep below)
    filter_latency_sec=0.080,         # Inline gateway latency (0.080s target vs 17.37s unoptimized Kaggle T4)
    hourly_clinical_wage=95.0,        # Blended clinical opportunity cost ($/hr)
    amortization_years=3,             # Standard software lifecycle to amortize one-time deployment cost
    include_max_ocr_cap=False,        # False = operational cost only; True = adds worst-case statutory OCR cap
    label="COMBINED DUMAR (PRODUCTION 80ms TARGET)"
):
    df = pd.read_csv(csv_path)
    effective_reduction = 1.0 - entity_miss_rate

    print("\n" + "=" * 96)
    print(f"STATIC BASELINE RISK CALCULATOR — {label}")
    print(
        f"Entity Recall Proxy: {effective_reduction * 100:.2f}% "
        f"(Miss Rate: {entity_miss_rate * 100:.2f}%) | "
        f"p(breach|PHI): {p_breach_given_phi:.5f} | "
        f"Latency: {filter_latency_sec:.3f} s | "
        f"OCR Cap Included: {include_max_ocr_cap}"
    )
    print("=" * 96)

    for archetype in ["Community", "Regional", "Academic"]:
        arch = df[df["archetype"] == archetype].set_index("variable")

        n_staff = float(arch.loc["N_staff", "mode_val"])
        u_direct = float(arch.loc["U_direct", "mode_val"])
        q_prompt = float(arch.loc["Q_prompt", "mode_val"])
        p_phi = float(arch.loc["P_phi", "mode_val"])

        c_base = float(arch.loc["C_base", "mode_val"])
        delta_c = float(arch.loc["Delta_C_shadow", "mode_val"])
        ocr_cap = float(arch.loc["Cap_OCR", "mode_val"])
        cost_lic = float(arch.loc["Cost_license", "mode_val"])
        cost_dep = float(arch.loc["Cost_deploy", "mode_val"])

        # Annual prompt volume (250 clinical workdays/yr)
        active_clinicians = n_staff * u_direct
        annual_total_prompts = active_clinicians * (q_prompt * 250)
        annual_phi_prompts = annual_total_prompts * p_phi

        # Severity: avoid treating max statutory OCR fine as guaranteed unless toggled on
        incident_severity = c_base + delta_c + (ocr_cap if include_max_ocr_cap else 0.0)

        # Expected annual breach count (Poisson lambda)
        lambda_unmitigated = annual_phi_prompts * p_breach_given_phi
        lambda_mitigated = lambda_unmitigated * entity_miss_rate

        # Probability of >= 1 reportable breach/yr (for reporting only; NOT used to cap ALE)
        p_any_unmitigated = 1.0 - math.exp(-lambda_unmitigated)
        p_any_mitigated = 1.0 - math.exp(-lambda_mitigated)

        # Expected Annual Loss (ALE) = Expected count * Cost per incident
        ale_unmitigated = lambda_unmitigated * incident_severity
        ale_mitigated = lambda_mitigated * incident_severity
        risk_reduction = ale_unmitigated - ale_mitigated

        # TCO: separate Year 1 vs 3-year amortized annual TCO
        lost_hours = (annual_total_prompts * filter_latency_sec) / 3600.0
        cost_latency = lost_hours * hourly_clinical_wage

        tco_year1 = cost_lic + cost_dep + cost_latency
        tco_amortized = cost_lic + (cost_dep / amortization_years) + cost_latency

        net_savings_y1 = risk_reduction - tco_year1
        net_savings_amort = risk_reduction - tco_amortized
        rosi_y1 = (net_savings_y1 / tco_year1) * 100.0
        rosi_amort = (net_savings_amort / tco_amortized) * 100.0

        print(f"\n[{archetype.upper()} HOSPITAL]")
        print(f"  • Active Shadow AI Users: {active_clinicians:,.0f} of {n_staff:,.0f} staff")
        print(f"  • Annual Prompts: {annual_total_prompts:,.0f} total | {annual_phi_prompts:,.0f} containing PHI")
        print(f"  • Severity per Incident: ${incident_severity:,.2f}")
        print(f"  • Expected Breaches/yr: {lambda_unmitigated:.3f} unmitigated -> {lambda_mitigated:.3f} mitigated")
        print(f"  • P(>=1 Breach/yr): {p_any_unmitigated * 100:.1f}% unmitigated -> {p_any_mitigated * 100:.1f}% mitigated")
        print(f"  • Expected Annual Loss (ALE): ${ale_unmitigated:,.2f} -> ${ale_mitigated:,.2f} (Saved: ${risk_reduction:,.2f})")
        print(f"  • Latency Drag Cost: ${cost_latency:,.2f}/yr ({lost_hours:,.1f} hrs @ ${hourly_clinical_wage:.0f}/hr)")
        print(f"  • Year 1 TCO: ${tco_year1:,.2f} | Net: ${net_savings_y1:,.2f} | ROSI: {rosi_y1:,.1f}%")
        print(f"  • {amortization_years}-Yr Amortized TCO: ${tco_amortized:,.2f}/yr | Net: ${net_savings_amort:,.2f}/yr | ROSI: {rosi_amort:,.1f}%")

    print("\n" + "=" * 96 + "\n")


if __name__ == "__main__":
    # 1. Production inline target (80 ms), operational severity only (no guaranteed max OCR fine)
    run_static_baseline(
        entity_miss_rate=0.0863,
        p_breach_given_phi=0.00005,
        filter_latency_sec=0.080,
        include_max_ocr_cap=False,
        label="BASE CASE: 80ms INLINE TARGET | OPERATIONAL SEVERITY"
    )

    # 2. Same setup, but using your unoptimized Kaggle T4 measured latency (17.37 s) as a stress test
    run_static_baseline(
        entity_miss_rate=0.0863,
        p_breach_given_phi=0.00005,
        filter_latency_sec=17.37,
        include_max_ocr_cap=False,
        label="STRESS TEST: MEASURED 17.37s KAGGLE T4 LATENCY"
    )

    # 3. Worst-case regulatory ceiling (includes max statutory OCR cap)
    run_static_baseline(
        entity_miss_rate=0.0863,
        p_breach_given_phi=0.00005,
        filter_latency_sec=0.080,
        include_max_ocr_cap=True,
        label="REGULATORY CEILING: 80ms INLINE + MAX OCR CAP"
    )
