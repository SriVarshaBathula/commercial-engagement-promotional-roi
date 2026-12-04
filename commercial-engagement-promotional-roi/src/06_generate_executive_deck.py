from pathlib import Path
import textwrap
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image

SCRIPT_PATH = Path(__file__).resolve()
ROOT_DIR = SCRIPT_PATH.parent.parent if SCRIPT_PATH.parent.name == "src" else SCRIPT_PATH.parent
OUT_DIR = ROOT_DIR / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

IMG_CANDIDATES = [
    OUT_DIR / "powerbi_dashboard.png",
    Path("outputs/powerbi_dashboard.png"),
    Path("powerbi_dashboard.png"),
]
PDF_PATH = OUT_DIR / "Commercial_Analytics_Executive_Summary.pdf"

NAVY = "#0F2942"
TEAL = "#008080"
SLATE = "#334155"
MUTED = "#64748B"
LIGHT_BG = "#F8FAFC"
ACCENT_BLUE = "#1D4ED8"
BORDER_GRAY = "#CBD5E1"


def find_dashboard_image():
    for p in IMG_CANDIDATES:
        if p.exists():
            return p
    return None


def new_slide(fig, slide_num, title, subtitle):
    fig.clf()
    fig.patch.set_facecolor(LIGHT_BG)

    # Top header bar with explicit solid Navy rectangle
    ax_hdr = fig.add_axes([0.0, 0.87, 1.0, 0.13])
    ax_hdr.set_xlim(0, 1)
    ax_hdr.set_ylim(0, 1)
    ax_hdr.axis("off")
    ax_hdr.add_patch(Rectangle((0, 0), 1, 1, facecolor=NAVY, edgecolor="none", transform=ax_hdr.transAxes))

    ax_hdr.text(
        0.04, 0.65, title, color="#FFFFFF", fontsize=17,
        fontweight="bold", va="center", parse_math=False
    )
    ax_hdr.text(
        0.04, 0.25, subtitle, color="#E2E8F0", fontsize=10,
        va="center", parse_math=False
    )
    ax_hdr.text(
        0.96, 0.50, f"Slide {slide_num} / 4", color="#93C5FD",
        fontsize=10, fontweight="bold", ha="right", va="center", parse_math=False
    )

    # Bottom footer bar
    ax_ftr = fig.add_axes([0.0, 0.0, 1.0, 0.045])
    ax_ftr.set_xlim(0, 1)
    ax_ftr.set_ylim(0, 1)
    ax_ftr.axis("off")
    ax_ftr.add_patch(Rectangle((0, 0), 1, 1, facecolor=LIGHT_BG, edgecolor="none", transform=ax_ftr.transAxes))
    ax_ftr.text(
        0.04, 0.5,
        "Commercial Analytics & Promotional ROI  |  Analytics Portfolio",
        color=MUTED, fontsize=8.5, va="center", parse_math=False
    )


def add_card(ax, x, y, w, h, title, bullets, accent=TEAL, wrap_width=58, line_step=0.042, bullet_gap=0.022):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.008,rounding_size=0.018",
        facecolor="white", edgecolor=BORDER_GRAY, linewidth=1.1
    )
    ax.add_patch(box)
    ax.plot([x + 0.014, x + 0.014], [y + 0.02, y + h - 0.02], color=accent, linewidth=3.5)

    title_y = y + h - 0.045
    ax.text(
        x + 0.028, title_y, title, color=NAVY, fontsize=11.5,
        fontweight="bold", va="top", parse_math=False
    )

    curr_y = title_y - 0.055
    for b in bullets:
        wrapped = textwrap.fill(b, width=wrap_width)
        lines = wrapped.split("\n")
        for idx, line in enumerate(lines):
            prefix = "•  " if idx == 0 else "   "
            if curr_y < y + 0.02:
                break
            ax.text(
                x + 0.028, curr_y, f"{prefix}{line}",
                color=SLATE, fontsize=9.3, va="top", parse_math=False
            )
            curr_y -= line_step
        curr_y -= bullet_gap


def build_pdf():
    img_path = find_dashboard_image()

    with PdfPages(PDF_PATH) as pdf:
        # Slide 1: Executive Overview & KPIs
        fig = plt.figure(figsize=(13.33, 7.5), dpi=150)
        new_slide(
            fig, 1,
            "Commercial Engagement & Promotional ROI Analysis",
            "End-to-End Pipeline: Data Hygiene, HCP Segmentation, Log-Linear Forecasting & ROI Simulation"
        )
        ax = fig.add_axes([0.04, 0.06, 0.92, 0.79])
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")

        kpi_specs = [
            ("4,320", "Commercial Records", "180 territories x 24 months"),
            ("$213.90M", "Total Net Sales", "Multi-tier HCP portfolio"),
            ("~2.00M", "Total Rx Volume", "Cross-region prescription demand"),
            ("8.00%", "Avg. Discount Rate", "Commercial net-to-gross baseline"),
        ]
        kw = 0.23
        gap = (1.0 - 4 * kw) / 3.0
        for i, (val, lbl, sub) in enumerate(kpi_specs):
            kx = i * (kw + gap)
            box = FancyBboxPatch(
                (kx, 0.75), kw, 0.22,
                boxstyle="round,pad=0.008,rounding_size=0.018",
                facecolor="white", edgecolor=BORDER_GRAY, linewidth=1.1
            )
            ax.add_patch(box)
            ax.text(kx + kw / 2, 0.905, val, color=ACCENT_BLUE, fontsize=17, fontweight="bold", ha="center", va="center", parse_math=False)
            ax.text(kx + kw / 2, 0.825, lbl, color=NAVY, fontsize=10, fontweight="bold", ha="center", va="center", parse_math=False)
            ax.text(kx + kw / 2, 0.778, sub, color=MUTED, fontsize=8.3, ha="center", va="center", parse_math=False)

        add_card(
            ax, 0.0, 0.02, 0.485, 0.69,
            "Business Problem & Analytical Scope",
            [
                "Commercial teams balance field rep calls, digital spend, and discounting across territories.",
                "Raw territory-month engagement logs require standardization before ROI and volume modeling.",
                "Segmented HCPs into Tier 1 (High Volume), Tier 2 (Growth), and Tier 3 (Emerging).",
                "Built an interactive Excel What-If Simulator (commercial_roi_simulator.xlsx) for scenario testing."
            ],
            accent=NAVY, wrap_width=58, line_step=0.042, bullet_gap=0.025
        )
        add_card(
            ax, 0.515, 0.02, 0.485, 0.69,
            "Methodology & Technical Stack",
            [
                "Python (pandas, NumPy, statsmodels / scikit-learn) for cleaning, segmentation, and modeling.",
                "Log-linear prescription volume regression capturing multiplicative commercial drivers.",
                "Achieved strong explanatory fit (R² ≈ 0.9485) across territory-month observations.",
                "Power BI Desktop dashboard plus automated executive deck for stakeholder decision-making."
            ],
            accent=TEAL, wrap_width=58, line_step=0.042, bullet_gap=0.025
        )
        pdf.savefig(fig)

        # Slide 2: Modeling & Forecasting Performance
        fig = plt.figure(figsize=(13.33, 7.5), dpi=150)
        new_slide(
            fig, 2,
            "Prescription Volume Modeling & Tier Dynamics",
            "Log-Linear Specification (R² ≈ 0.9485) & Commercial Performance Across HCP Tiers"
        )
        ax = fig.add_axes([0.04, 0.06, 0.92, 0.79])
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")

        add_card(
            ax, 0.0, 0.53, 1.0, 0.44,
            "Log-Linear Prescription Model Highlights",
            [
                "Modeling log-transformed Rx volume captures diminishing marginal returns and elasticity effects across commercial inputs.",
                "Explains ~94.85% of variance (R² ≈ 0.9485) across 4,320 territory-month records (180 territories over 24 months).",
                "Enables scenario simulation in Excel by adjusting promotional levers and observing projected Rx and net sales lift."
            ],
            accent=ACCENT_BLUE, wrap_width=122, line_step=0.045, bullet_gap=0.02
        )
        add_card(
            ax, 0.0, 0.02, 0.485, 0.47,
            "HCP Tier & Regional Patterns",
            [
                "Tier 1 (High Volume) anchors core net sales and Rx volume across all four regions.",
                "South and North lead regional Rx volume, followed by West and East.",
                "Seasonal trajectory across Jan 2024–Dec 2025 highlights mid-year peaks and tier-level gaps."
            ],
            accent=TEAL, wrap_width=58, line_step=0.042, bullet_gap=0.022
        )
        add_card(
            ax, 0.515, 0.02, 0.485, 0.47,
            "Commercial & Promotional Levers",
            [
                "Tracks rep_calls, rep_spend_usd, digital_spend_usd, discount_pct, and competitor_share.",
                "Supports targeted resource reallocation rather than uniform across-the-board spend increases.",
                "Pairs predictive Rx elasticity with gross-to-net discount trade-offs in the simulator."
            ],
            accent=NAVY, wrap_width=58, line_step=0.042, bullet_gap=0.022
        )
        pdf.savefig(fig)

        # Slide 3: Power BI Interactive Dashboard
        fig = plt.figure(figsize=(13.33, 7.5), dpi=150)
        new_slide(
            fig, 3,
            "Executive Power BI Dashboard",
            "Interactive Filtering by Region & HCP Tier Across Sales Trends, Rx Volume & Spend"
        )
        ax_img = fig.add_axes([0.04, 0.13, 0.92, 0.71])
        ax_img.set_xticks([])
        ax_img.set_yticks([])
        for spine in ax_img.spines.values():
            spine.set_edgecolor(BORDER_GRAY)
            spine.set_linewidth(1.1)

        if img_path is not None:
            img = Image.open(img_path)
            ax_img.imshow(img, aspect="auto")
        else:
            ax_img.add_patch(Rectangle((0, 0), 1, 1, facecolor="white", edgecolor="none", transform=ax_img.transAxes))
            ax_img.text(
                0.5, 0.5,
                "Save powerbi_dashboard.png in outputs/ and re-run to embed the dashboard screenshot.",
                ha="center", va="center", fontsize=12, color=NAVY, parse_math=False
            )

        ax_cap = fig.add_axes([0.04, 0.055, 0.92, 0.06])
        ax_cap.set_xlim(0, 1)
        ax_cap.set_ylim(0, 1)
        ax_cap.axis("off")
        ax_cap.text(
            0.0, 0.5,
            "Key Visuals: Top KPI cards ($213.90M net sales, ~2.00M Rx, 8.00% avg discount)  |  Left slicers (Region, HCP Tier)  |  Monthly trend, Regional Rx & Spend views.",
            fontsize=9.0, color=SLATE, va="center", parse_math=False
        )
        pdf.savefig(fig)

        # Slide 4: Recommendations & Commercial Next Steps
        fig = plt.figure(figsize=(13.33, 7.5), dpi=150)
        new_slide(
            fig, 4,
            "Strategic Recommendations & Next Steps",
            "Actionable Commercial Playbook for Territory Targeting, Spend Efficiency & Scenario Planning"
        )
        ax = fig.add_axes([0.04, 0.06, 0.92, 0.79])
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")

        add_card(
            ax, 0.0, 0.52, 1.0, 0.45,
            "Priority Commercial Actions",
            [
                "Protect & Retain Tier 1 Accounts: Maintain high-touch engagement and monitor discount leakage in top-performing territories.",
                "Scale High-ROI Tier 2 Growth Pockets: Shift incremental digital and rep effort toward high-responsiveness Tier 2 segments in South & North.",
                "Disciplined Discount Governance: Use What-If sensitivity scenarios to test whether discount concessions generate net-positive Rx lift."
            ],
            accent=TEAL, wrap_width=122, line_step=0.045, bullet_gap=0.02
        )
        add_card(
            ax, 0.0, 0.02, 0.485, 0.46,
            "Model & Data Enhancements",
            [
                "Validate out-of-sample rolling backtests across seasonal months.",
                "Test interaction terms between digital spend, call frequency, and competitive share.",
                "Incorporate territory-level margin/COGS inputs to evaluate true net contribution."
            ],
            accent=ACCENT_BLUE, wrap_width=58, line_step=0.042, bullet_gap=0.022
        )
        add_card(
            ax, 0.515, 0.02, 0.485, 0.46,
            "Portfolio & Interview Readiness",
            [
                "Deliverables: Cleaned data pipeline, Excel What-If Simulator, Power BI .pbix, and 4-slide PDF.",
                "Ready to walk through model assumptions, R² ≈ 0.9485 fit, and commercial trade-offs.",
                "Commercial Analytics & Promotional ROI Portfolio."
            ],
            accent=NAVY, wrap_width=58, line_step=0.042, bullet_gap=0.022
        )
        pdf.savefig(fig)

    plt.close("all")
    print(f"Saved PDF to: {PDF_PATH}")
    if img_path is not None:
        print(f"Embedded screenshot from: {img_path}")
    else:
        print("Note: powerbi_dashboard.png not found yet; Slide 3 shows a placeholder.")


if __name__ == "__main__":
    build_pdf()