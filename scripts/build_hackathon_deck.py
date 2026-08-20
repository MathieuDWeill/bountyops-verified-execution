#!/usr/bin/env python3
"""Build the public BountyOps Verified Execution hackathon deck."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "BountyOps_Verified_Execution_Deck.pdf"

W, H = landscape((7.5 * inch, 13.333333 * inch))

BG = colors.HexColor("#07090f")
PANEL = colors.HexColor("#0e1320")
PANEL2 = colors.HexColor("#121a2a")
LINE = colors.HexColor("#243047")
TEXT = colors.HexColor("#f3f7ff")
MUTED = colors.HexColor("#8d9bb3")
BLUE = colors.HexColor("#58a6ff")
GREEN = colors.HexColor("#59f0a7")
AMBER = colors.HexColor("#ffd166")
RED = colors.HexColor("#ff6b6b")

GITHUB_URL = "https://github.com/MathieuDWeill/bountyops-verified-execution"
DEMO_URL = (
    "https://github.com/MathieuDWeill/bountyops-verified-execution/blob/main/"
    "dist/demo_video/bountyops_verified_execution_demo_v2.mp4"
)
PROOF_URL = (
    "https://github.com/MathieuDWeill/bountyops-verified-execution/blob/main/"
    "docs/TESTNET_PROOF.md"
)

TRUST_GATE = "0x33145C082811c5E88ce055DAD816aE540a89da94"
SOURCE_TX = "0xf8b558f2dd6161ab02ae8672f4127c15331652867f3fc2cfa9249f1a23676c67"
CREDIT_TX = "0x644834f07a3a20e909ce5472d41dc10c210a702e04fcd8b63c73a7bf779cb8a4"
DELIVERY_ID = "84df62bc-7136-4183-9070-677446195526"


def short(value: str) -> str:
    return f"{value[:8]}...{value[-6:]}"


def page(c: canvas.Canvas, n: int, title: str) -> None:
    c.setFillColor(BG)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setStrokeColor(colors.Color(0.22, 0.45, 0.86, alpha=0.25))
    c.setLineWidth(1)
    for i in range(7):
        x = 0.8 * inch + i * 1.8 * inch
        c.line(x, 0.4 * inch, x + 1.4 * inch, H - 0.4 * inch)

    c.setFillColor(MUTED)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(0.48 * inch, H - 0.38 * inch, "CROO x ATTESTCOIN x CREDITCOIN")
    c.drawRightString(W - 0.48 * inch, H - 0.38 * inch, f"{n}/6")
    c.setFillColor(TEXT)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(0.48 * inch, H - 0.68 * inch, title)


def label(c: canvas.Canvas, text: str, x: float, y: float, color=BLUE) -> None:
    c.setFillColor(color)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(x, y, text.upper())


def title(c: canvas.Canvas, text: str, x: float, y: float, size=42) -> None:
    c.setFillColor(TEXT)
    c.setFont("Helvetica-Bold", size)
    c.drawString(x, y, text)


def body(c: canvas.Canvas, text: str, x: float, y: float, size=19, leading=25) -> None:
    c.setFillColor(colors.HexColor("#c9d5e8"))
    c.setFont("Helvetica", size)
    for i, line in enumerate(text.split("\n")):
        c.drawString(x, y - i * leading, line)


def pill(c: canvas.Canvas, text: str, x: float, y: float, w: float, color, fill=None) -> None:
    c.setStrokeColor(color)
    c.setFillColor(fill or colors.Color(color.red, color.green, color.blue, alpha=0.10))
    c.roundRect(x, y, w, 0.42 * inch, 8, stroke=1, fill=1)
    c.setFillColor(TEXT)
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(x + w / 2, y + 0.15 * inch, text)


def small_pill(c: canvas.Canvas, text: str, x: float, y: float, w: float, color) -> None:
    c.setStrokeColor(color)
    c.setFillColor(colors.Color(color.red, color.green, color.blue, alpha=0.10))
    c.roundRect(x, y, w, 0.34 * inch, 7, stroke=1, fill=1)
    c.setFillColor(TEXT)
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(x + w / 2, y + 0.12 * inch, text)


def card(c: canvas.Canvas, x: float, y: float, w: float, h: float) -> None:
    c.setStrokeColor(LINE)
    c.setFillColor(PANEL)
    c.roundRect(x, y, w, h, 10, stroke=1, fill=1)


def arrow(c: canvas.Canvas, x1: float, y1: float, x2: float, y2: float, color=BLUE) -> None:
    c.setStrokeColor(color)
    c.setLineWidth(2)
    c.line(x1, y1, x2, y2)
    c.setFillColor(color)
    c.circle(x2, y2, 3, stroke=0, fill=1)


def footer_links(c: canvas.Canvas) -> None:
    y = 0.36 * inch
    c.setFont("Helvetica", 8)
    c.setFillColor(MUTED)
    c.drawString(0.48 * inch, y, "GitHub")
    c.linkURL(GITHUB_URL, (0.48 * inch, y - 2, 0.95 * inch, y + 10), relative=0)
    c.drawString(1.1 * inch, y, "Demo video")
    c.linkURL(DEMO_URL, (1.1 * inch, y - 2, 1.85 * inch, y + 10), relative=0)
    c.drawString(2.12 * inch, y, "Testnet proof")
    c.linkURL(PROOF_URL, (2.12 * inch, y - 2, 3.0 * inch, y + 10), relative=0)


def slide_title(c: canvas.Canvas) -> None:
    page(c, 1, "TITLE")
    label(c, "BountyOps Verified Execution", 0.72 * inch, 4.95 * inch, GREEN)
    title(c, "Paid orders", 0.72 * inch, 4.2 * inch, 54)
    title(c, "should not mean", 0.72 * inch, 3.48 * inch, 54)
    title(c, "blind execution.", 0.72 * inch, 2.76 * inch, 54)
    body(c, "CROO x Attestcoin x Creditcoin", 0.78 * inch, 2.05 * inch, 24, 30)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 12)
    c.drawString(0.78 * inch, 1.56 * inch, "Mathieu D. WEILL - Solo Builder")
    pill(c, "REAL TESTNET E2E", 8.4 * inch, 4.6 * inch, 2.6 * inch, GREEN)
    pill(c, "NO MOCKS", 8.75 * inch, 3.95 * inch, 1.9 * inch, AMBER)
    footer_links(c)


def slide_problem(c: canvas.Canvas) -> None:
    page(c, 2, "PROBLEM")
    title(c, "Payment is not proof.", 0.65 * inch, 4.55 * inch, 46)
    body(
        c,
        "Autonomous agents can receive payment\nand trigger actions.\n\n"
        "But payment does not prove that\nrequired external conditions are true.",
        0.72 * inch,
        3.65 * inch,
        23,
        31,
    )
    card(c, 7.0 * inch, 1.3 * inch, 4.9 * inch, 3.5 * inch)
    pill(c, "PAID ORDER", 7.55 * inch, 4.05 * inch, 1.7 * inch, BLUE)
    arrow(c, 8.4 * inch, 3.95 * inch, 8.4 * inch, 3.35 * inch, AMBER)
    pill(c, "UNKNOWN REALITY", 7.25 * inch, 2.8 * inch, 2.25 * inch, AMBER)
    arrow(c, 8.4 * inch, 2.7 * inch, 8.4 * inch, 2.1 * inch, RED)
    pill(c, "RISKY ACTION", 7.5 * inch, 1.55 * inch, 1.85 * inch, RED)
    footer_links(c)


def slide_solution(c: canvas.Canvas) -> None:
    page(c, 3, "SOLUTION")
    title(c, "Verified Execution", 0.64 * inch, 4.85 * inch, 44)
    body(c, "Attestcoin turns verified cross-chain facts\ninto permission to act.", 0.72 * inch, 4.12 * inch, 24, 31)
    steps = [
        ("CROO paid order", BLUE),
        ("BLOCKED", AMBER),
        ("Attestcoin evidence", BLUE),
        ("Creditcoin verification", BLUE),
        ("VERIFIED", GREEN),
        ("EXECUTED", GREEN),
        ("CROO delivery accepted", GREEN),
    ]
    x = 0.72 * inch
    y = 2.55 * inch
    widths = [1.45, 1.05, 1.55, 1.8, 1.1, 1.1, 1.85]
    for i, ((text, color), width) in enumerate(zip(steps, widths, strict=True)):
        small_pill(c, text, x, y, width * inch, color)
        x += width * inch + 0.13 * inch
        if i < len(steps) - 1:
            arrow(c, x - 0.10 * inch, y + 0.17 * inch, x + 0.05 * inch, y + 0.17 * inch, color)
            x += 0.08 * inch
    footer_links(c)


def slide_architecture(c: canvas.Canvas) -> None:
    page(c, 4, "ARCHITECTURE")
    title(c, "Trust boundary in the execution path", 0.64 * inch, 5.0 * inch, 35)
    nodes = [
        ("CROO", "paid order", BLUE),
        ("Trust Policy", "deterministic gate", AMBER),
        ("Attestcoin", "cross-chain proof", BLUE),
        ("BountyOpsTrustGate", "on Creditcoin", GREEN),
        ("EvidenceAccepted", "confirmed receipt", GREEN),
        ("Authorization", "permission to act", GREEN),
        ("BountyOps", "executes", BLUE),
        ("CROO", "delivery accepted", GREEN),
    ]
    x0 = 0.7 * inch
    y0 = 3.35 * inch
    gap = 0.18 * inch
    w = 1.22 * inch
    for i, (head, sub, color) in enumerate(nodes):
        x = x0 + i * (w + gap)
        card(c, x, y0, w, 1.0 * inch)
        c.setFillColor(color)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(x + w / 2, y0 + 0.58 * inch, head)
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 8)
        c.drawCentredString(x + w / 2, y0 + 0.32 * inch, sub)
        if i < len(nodes) - 1:
            arrow(c, x + w + 0.05 * inch, y0 + 0.5 * inch, x + w + gap - 0.05 * inch, y0 + 0.5 * inch)
    body(c, "The LLM and worker cannot override the gate.", 0.72 * inch, 1.78 * inch, 24, 30)
    footer_links(c)


def evidence_row(c: canvas.Canvas, label_text: str, value: str, y: float) -> None:
    c.setFillColor(MUTED)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(0.82 * inch, y, label_text)
    c.setFillColor(TEXT)
    c.setFont("Courier", 10)
    c.drawString(3.1 * inch, y, value)


def slide_proof(c: canvas.Canvas) -> None:
    page(c, 5, "REAL E2E PROOF")
    pill(c, "REAL TESTNET E2E - NOT A MOCK", 0.72 * inch, 5.0 * inch, 3.55 * inch, GREEN)
    card(c, 0.72 * inch, 1.05 * inch, 11.75 * inch, 3.55 * inch)
    evidence_row(c, "TrustGate", short(TRUST_GATE), 4.0 * inch)
    evidence_row(c, "Source tx", short(SOURCE_TX), 3.48 * inch)
    evidence_row(c, "Creditcoin tx", short(CREDIT_TX), 2.96 * inch)
    evidence_row(c, "EvidenceAccepted", "confirmed - Creditcoin block 5343640", 2.44 * inch)
    evidence_row(c, "CROO delivery", f"{short(DELIVERY_ID)} - accepted", 1.92 * inch)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 11)
    c.drawString(0.82 * inch, 1.36 * inch, "Full explorer-verifiable evidence is linked from TESTNET_PROOF.md.")
    footer_links(c)


def slide_vision(c: canvas.Canvas) -> None:
    page(c, 6, "VISION")
    title(c, "A reusable trust primitive", 0.66 * inch, 4.9 * inch, 42)
    items = [("AI agents", BLUE), ("DeFi", GREEN), ("RWA", AMBER), ("DePIN", BLUE), ("autonomous commerce", GREEN)]
    x = 0.72 * inch
    y = 3.5 * inch
    for text, color in items:
        pill(c, text, x, y, 2.15 * inch, color)
        x += 2.35 * inch
    title(c, "Prove reality before you act.", 0.72 * inch, 1.92 * inch, 36)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 14)
    c.drawString(0.76 * inch, 1.45 * inch, "BountyOps Verified Execution - Mathieu D. WEILL, Solo Builder")
    footer_links(c)


def build() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUT), pagesize=(W, H))
    c.setTitle("BountyOps Verified Execution")
    c.setAuthor("Mathieu D. WEILL")
    for slide in [slide_title, slide_problem, slide_solution, slide_architecture, slide_proof, slide_vision]:
        slide(c)
        c.showPage()
    c.save()
    print(OUT)


if __name__ == "__main__":
    build()
