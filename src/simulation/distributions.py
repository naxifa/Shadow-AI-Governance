import os
import json
from datetime import datetime, timezone
import numpy as np
import pandas as pd

# ==============================================================================
# 1. PARAMETRIC PROBABILITY DISTRIBUTIONS
# ==============================================================================

def sample_pert(low, mode, high, size=10000, lambd=4.0, rng=None):
    """Beta-PERT distribution for bounded behavioral and operational rates."""
    if high <= low:
        return np.full(size, mode, dtype=float)
    rng = rng or np.random.default_rng()
    alpha = 1.0 + lambd * (mode - low) / (high - low)
    beta = 1.0 + lambd * (high - mode) / (high - low)
    return low + rng.beta(alpha, beta, size=size) * (high - low)

def sample_triangular(low, mode, high, size=10000, rng=None):
    """Triangular distribution for bounded operational parameters."""
    if high <= low:
        return np.full(size, mode, dtype=float)
    rng = rng or np.random.default_rng()
    return rng.triangular(left=low, mode=mode, right=high, size=size)

def sample_lognormal_from_mode(min_p5, mode_val, max_p95, size=10000, rng=None):
    """
    Log-Normal distribution parameterized from the true mode and a 90% interval
    (5th to 95th percentile span: 2 * 1.645 = 3.29 standard deviations).
    Note: mode = exp(mu - sigma^2) => mu = ln(mode) + sigma^2.
    """
    rng = rng or np.random.default_rng()
    sigma = (np.log(max_p95) - np.log(min_p5)) / 3.29
    mu = np.log(mode_val) + sigma**2
    return rng.lognormal(mean=mu, sigma=sigma, size=size)

# ==============================================================================
# 2. MONTE CARLO SIMULATION & PERSISTENCE
# ==============================================================================

RESULTS_DIR = "src/data/results"

def run_monte_carlo(
    csv_path="data/parameters/archetype_distributions.csv",
    trials=10000,
    miss_rate_low=0.0703,             # MTSamples empirical FN rate (best-case domain)
    miss_rate_mode=0.0863,            # Combined DUMAR empirical FN rate
    miss_rate_high=0.1023,            # PMC-Patients empirical FN rate (harder domain)
    p_breach_low=1e-5,                # Low-end per-PHI-prompt conversion prior
    p_breach_mode=5e-5,               # Mid-range per-PHI-prompt conversion prior
    p_breach_high=1e-4,               # High-end per-PHI-prompt conversion prior
    filter_latency_sec=0.080,         # 0.080s inline target vs 17.37s measured Kaggle T4
    hourly_clinical_wage=95.0,
    amortization_years=3,
    include_max_ocr_cap=False,
    seed=42,
    tag="base_case_80ms",
    label="BASE CASE: 80ms INLINE TARGET | OPERATIONAL SEVERITY",
    save_results=True
):
    rng = np.random.default_rng(seed)

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Configuration file not found at: {csv_path}")

    df = pd.read_csv(csv_path)

    print("\n" + "=" * 96)
    print(f"MONTE CARLO RISK SIMULATION ({trials:,} TRIALS) — {label}")
    print(
        f"Miss Rate PERT: [{miss_rate_low*100:.2f}%, {miss_rate_mode*100:.2f}%, {miss_rate_high*100:.2f}%] "
        f"(Entity-Level Proxy) | Latency: {filter_latency_sec:.3f} s | OCR Cap: {include_max_ocr_cap}"
    )
    print("=" * 96)

    results_table = []

    for archetype in ["Community", "Regional", "Academic"]:
        arch = df[df["archetype"] == archetype].set_index("variable")

        # Stochastic Operational & Cost Draws
        n_staff = sample_triangular(
            float(arch.loc["N_staff", "min_val"]),
            float(arch.loc["N_staff", "mode_val"]),
            float(arch.loc["N_staff", "max_val"]),
            size=trials, rng=rng
        )
        u_direct = sample_pert(
            float(arch.loc["U_direct", "min_val"]),
            float(arch.loc["U_direct", "mode_val"]),
            float(arch.loc["U_direct", "max_val"]),
            size=trials, rng=rng
        )
        q_prompt = sample_triangular(
            float(arch.loc["Q_prompt", "min_val"]),
            float(arch.loc["Q_prompt", "mode_val"]),
            float(arch.loc["Q_prompt", "max_val"]),
            size=trials, rng=rng
        )
        p_phi = sample_pert(
            float(arch.loc["P_phi", "min_val"]),
            float(arch.loc["P_phi", "mode_val"]),
            float(arch.loc["P_phi", "max_val"]),
            size=trials, rng=rng
        )
        c_base = sample_lognormal_from_mode(
            float(arch.loc["C_base", "min_val"]),
            float(arch.loc["C_base", "mode_val"]),
            float(arch.loc["C_base", "max_val"]),
            size=trials, rng=rng
        )
        delta_c = sample_triangular(
            float(arch.loc["Delta_C_shadow", "min_val"]),
            float(arch.loc["Delta_C_shadow", "mode_val"]),
            float(arch.loc["Delta_C_shadow", "max_val"]),
            size=trials, rng=rng
        )
        ocr_cap = float(arch.loc["Cap_OCR", "mode_val"]) if include_max_ocr_cap else 0.0
        cost_lic = sample_triangular(
            float(arch.loc["Cost_license", "min_val"]),
            float(arch.loc["Cost_license", "mode_val"]),
            float(arch.loc["Cost_license", "max_val"]),
            size=trials, rng=rng
        )
        cost_deploy = sample_triangular(
            float(arch.loc["Cost_deploy", "min_val"]),
            float(arch.loc["Cost_deploy", "mode_val"]),
            float(arch.loc["Cost_deploy", "max_val"]),
            size=trials, rng=rng
        )

        # Stochastic Model-Performance & Conversion Draws (no longer frozen)
        entity_miss_rate = sample_pert(miss_rate_low, miss_rate_mode, miss_rate_high, size=trials, rng=rng)
        p_breach = sample_pert(p_breach_low, p_breach_mode, p_breach_high, size=trials, rng=rng)

        # Operational Volume & Severity
        active_clinicians = n_staff * u_direct
        annual_prompts = active_clinicians * (q_prompt * 250)
        phi_prompts = annual_prompts * p_phi
        incident_severity = c_base + delta_c + ocr_cap

        # Poisson Expected Frequency (for ALE) & Discrete Counts (for tail risk)
        lambda_unmitigated = phi_prompts * p_breach
        lambda_mitigated = lambda_unmitigated * entity_miss_rate

        p_any_unmitigated = 1.0 - np.exp(-lambda_unmitigated)
        p_any_mitigated = 1.0 - np.exp(-lambda_mitigated)

        ale_unmitigated = lambda_unmitigated * incident_severity
        ale_mitigated = lambda_mitigated * incident_severity
        risk_reduction = ale_unmitigated - ale_mitigated

        # TCO: Year 1 vs 3-Year Amortized
        cost_latency = (annual_prompts * filter_latency_sec / 3600.0) * hourly_clinical_wage
        tco_y1 = np.maximum(cost_lic + cost_deploy + cost_latency, 1.0)
        tco_amort = np.maximum(cost_lic + (cost_deploy / amortization_years) + cost_latency, 1.0)

        net_y1 = risk_reduction - tco_y1
        net_amort = risk_reduction - tco_amort
        rosi_y1 = (net_y1 / tco_y1) * 100.0
        rosi_amort = (net_amort / tco_amort) * 100.0

        print(f"\n[{archetype.upper()} HOSPITAL ARCHETYPE]")
        print(f"  • P(>=1 Breach) Unmitigated : {np.median(p_any_unmitigated)*100:5.2f}%  [5th: {np.percentile(p_any_unmitigated, 5)*100:5.2f}% | 95th: {np.percentile(p_any_unmitigated, 95)*100:5.2f}%]")
        print(f"  • P(>=1 Breach) Mitigated   : {np.median(p_any_mitigated)*100:5.2f}%  [5th: {np.percentile(p_any_mitigated, 5)*100:5.2f}% | 95th: {np.percentile(p_any_mitigated, 95)*100:5.2f}%]")
        print(f"  • ALE Unmitigated (Median)  : ${np.median(ale_unmitigated):>12,.2f}  [5th: ${np.percentile(ale_unmitigated, 5):>10,.2f} | 95th: ${np.percentile(ale_unmitigated, 95):>12,.2f}]")
        print(f"  • ALE Mitigated (Median)    : ${np.median(ale_mitigated):>12,.2f}  [5th: ${np.percentile(ale_mitigated, 5):>10,.2f} | 95th: ${np.percentile(ale_mitigated, 95):>12,.2f}]")
        print(f"  • Year 1 TCO (Median)       : ${np.median(tco_y1):>12,.2f} | Net: ${np.median(net_y1):>12,.2f}")
        print(f"  • Year 1 ROSI (Median)      : {np.median(rosi_y1):>10.1f}%  [5th: {np.percentile(rosi_y1, 5):>7.1f}% | 95th: {np.percentile(rosi_y1, 95):>9.1f}%]")
        print(f"  • 3-Yr Amort TCO (Median)   : ${np.median(tco_amort):>12,.2f} | Net: ${np.median(net_amort):>12,.2f}")
        print(f"  • 3-Yr Amort ROSI (Median)  : {np.median(rosi_amort):>10.1f}%  [5th: {np.percentile(rosi_amort, 5):>7.1f}% | 95th: {np.percentile(rosi_amort, 95):>9.1f}%]")

        results_table.append({
            "archetype": archetype,
            "annual_prompts_median": int(np.median(annual_prompts)),
            "p_any_unmit_median": float(np.median(p_any_unmitigated)),
            "p_any_mit_median": float(np.median(p_any_mitigated)),
            "ale_unmit_p5": float(np.percentile(ale_unmitigated, 5)),
            "ale_unmit_median": float(np.median(ale_unmitigated)),
            "ale_unmit_p95": float(np.percentile(ale_unmitigated, 95)),
            "ale_mit_p5": float(np.percentile(ale_mitigated, 5)),
            "ale_mit_median": float(np.median(ale_mitigated)),
            "ale_mit_p95": float(np.percentile(ale_mitigated, 95)),
            "tco_y1_median": float(np.median(tco_y1)),
            "net_y1_p5": float(np.percentile(net_y1, 5)),
            "net_y1_median": float(np.median(net_y1)),
            "net_y1_p95": float(np.percentile(net_y1, 95)),
            "rosi_y1_p5": float(np.percentile(rosi_y1, 5)),
            "rosi_y1_median": float(np.median(rosi_y1)),
            "rosi_y1_p95": float(np.percentile(rosi_y1, 95)),
            "tco_amort_median": float(np.median(tco_amort)),
            "net_amort_p5": float(np.percentile(net_amort, 5)),
            "net_amort_median": float(np.median(net_amort)),
            "net_amort_p95": float(np.percentile(net_amort, 95)),
            "rosi_amort_p5": float(np.percentile(rosi_amort, 5)),
            "rosi_amort_median": float(np.median(rosi_amort)),
            "rosi_amort_p95": float(np.percentile(rosi_amort, 95)),
        })

    summary_df = pd.DataFrame(results_table)

    if save_results:
        os.makedirs(RESULTS_DIR, exist_ok=True)
        csv_out = os.path.join(RESULTS_DIR, f"monte_carlo_{tag}.csv")
        json_out = os.path.join(RESULTS_DIR, f"monte_carlo_{tag}.json")
        summary_df.to_csv(csv_out, index=False)

        metadata = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "trials": trials,
            "miss_rate_pert": [miss_rate_low, miss_rate_mode, miss_rate_high],
            "p_breach_pert": [p_breach_low, p_breach_mode, p_breach_high],
            "filter_latency_sec": filter_latency_sec,
            "include_max_ocr_cap": include_max_ocr_cap,
            "results": results_table,
        }
        with open(json_out, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

        print(f"\nSaved to: {csv_out} & {json_out}")

    print("\n" + "=" * 96)
    return summary_df


if __name__ == "__main__":
    run_monte_carlo(
        filter_latency_sec=0.080,
        include_max_ocr_cap=False,
        tag="base_case_80ms",
        label="BASE CASE: 80ms INLINE TARGET | OPERATIONAL SEVERITY",
    )
    run_monte_carlo(
        filter_latency_sec=17.37,
        include_max_ocr_cap=False,
        tag="stress_17_37s_t4",
        label="STRESS TEST: MEASURED 17.37s KAGGLE T4 LATENCY",
    )
    run_monte_carlo(
        filter_latency_sec=0.080,
        include_max_ocr_cap=True,
        tag="regulatory_ceiling_ocr",
        label="REGULATORY CEILING: 80ms INLINE + MAX OCR CAP",
    )
