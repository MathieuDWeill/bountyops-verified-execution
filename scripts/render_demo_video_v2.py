#!/usr/bin/env python3
from __future__ import annotations

import asyncio
import html
import json
import shutil
import subprocess
from urllib.request import Request, urlopen
from pathlib import Path

import edge_tts


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "demo_video"
V2 = OUT / "bountyops_verified_execution_demo_v2.mp4"
CONTACT = OUT / "bountyops_verified_execution_demo_v2_contact_sheet.jpg"
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
VOICE = "en-US-GuyNeural"
VOICE_RATE = "+28%"
FPS = 30

EVIDENCE = {
    "order": "309537b9-d304-4ccb-ad41-b096b55f81af",
    "trust_gate": "0x33145C082811c5E88ce055DAD816aE540a89da94",
    "source_tx": "0xf8b558f2dd6161ab02ae8672f4127c15331652867f3fc2cfa9249f1a23676c67",
    "credit_tx": "0x644834f07a3a20e909ce5472d41dc10c210a702e04fcd8b63c73a7bf779cb8a4",
    "credit_block": "5343640",
    "delivery": "84df62bc-7136-4183-9070-677446195526",
}

EXPLORERS = {
    "source": f"https://eth-sepolia.blockscout.com/api/v2/transactions/{EVIDENCE['source_tx']}",
    "credit": f"https://creditcoin-testnet.blockscout.com/api/v2/transactions/{EVIDENCE['credit_tx']}",
}

STAGES = [
    ("CROO", "ORDER RECEIVED", "Paid order reached the live worker.", "309537...81af"),
    ("TRUST POLICY", "External evidence required", "Deterministic gate before the agent runs.", "buyer_authorization"),
    ("BLOCKED", "WAITING FOR EVIDENCE", "The same paid order is refused before proof exists.", "missing receipt"),
    ("ATTESTCOIN", "Source transaction attested", "BountyAuthorized on Sepolia block 11530076.", "0xf8b5...6c67"),
    ("CREDITCOIN", "EvidenceAccepted ✓", "TrustGate accepted proof in block 5343640.", "0x6448...b8a4"),
    ("TRUST POLICY", "VERIFIED ✓", "Receipt is successful and bound to this order.", "policy passed"),
    ("BOUNTYOPS", "EXECUTED ✓", "Existing run_bountyops(...) path completed.", "run_bountyops"),
    ("CROO", "DELIVERY ACCEPTED ✓", "Delivery completed and accepted.", "84df...5526"),
]

SLIDES = [
    {
        "kind": "opening",
        "min_duration": 5.0,
        "narration": "Paid orders should not mean blind execution. This is BountyOps Verified Execution for CROO.",
    },
    {
        "kind": "dashboard",
        "active": 0,
        "kicker": "CROO",
        "headline": "ORDER RECEIVED",
        "callout": "The completed real E2E starts with a paid CROO order reaching the live worker.",
        "min_duration": 6.5,
        "narration": "A real paid CROO order reaches the BountyOps worker. Normally, this is where an autonomous agent would immediately act.",
    },
    {
        "kind": "blocked",
        "active": 2,
        "kicker": "Trust boundary",
        "headline": "EXECUTION BLOCKED",
        "callout": "Waiting for cryptographic evidence.",
        "min_duration": 7.0,
        "narration": "BountyOps does something different. The trust policy blocks execution. It is waiting for cryptographic evidence, not a promise from the worker.",
    },
    {
        "kind": "dashboard",
        "active": 3,
        "kicker": "Attestcoin",
        "headline": "Source transaction attested",
        "callout": "The required source-chain fact exists on Ethereum Sepolia.",
        "min_duration": 6.0,
        "narration": "The required external fact is emitted on Ethereum Sepolia, then becomes available to the Attestcoin proof flow.",
    },
    {
        "kind": "explorer",
        "image": "source_explorer.png",
        "kicker": "Real source explorer",
        "headline": "Sepolia source transaction",
        "callout": EVIDENCE["source_tx"],
        "min_duration": 4.0,
        "narration": "This is the real source transaction used in the completed run.",
    },
    {
        "kind": "dashboard",
        "active": 4,
        "kicker": "Creditcoin",
        "headline": "EvidenceAccepted ✓",
        "callout": "The TrustGate accepts the Attestcoin proof on Creditcoin.",
        "min_duration": 6.5,
        "narration": "The proof is submitted to BountyOpsTrustGate on Creditcoin. The confirmed transaction emits EvidenceAccepted.",
    },
    {
        "kind": "explorer",
        "image": "credit_explorer.png",
        "kicker": "Real Creditcoin explorer",
        "headline": "Verification transaction confirmed",
        "callout": EVIDENCE["credit_tx"],
        "min_duration": 4.0,
        "narration": "Here is the real Creditcoin verification transaction, confirmed in block 5343640.",
    },
    {
        "kind": "authorized",
        "active": 5,
        "kicker": "Verified Execution",
        "headline": "EXECUTION AUTHORIZED ✓",
        "callout": "BLOCKED → EvidenceAccepted → VERIFIED",
        "min_duration": 7.0,
        "narration": "Now the transition is decisive. The order moves from blocked, to EvidenceAccepted, to verified. Execution is authorized.",
    },
    {
        "kind": "delivered",
        "active": 7,
        "kicker": "Business outcome",
        "headline": "BOUNTYOPS EXECUTED ✓  CROO DELIVERY ACCEPTED ✓",
        "callout": "The same CROO order completes only after verification.",
        "min_duration": 7.0,
        "narration": "Only after verification does BountyOps run. The result is not just execution. CROO accepts the delivery.",
    },
    {
        "kind": "final",
        "min_duration": 9.0,
        "narration": "CROO, Trust Policy, Attestcoin and Creditcoin, Verified Execution, then BountyOps. Autonomous agents can work. Verified Execution lets them prove reality before they act.",
    },
]


def short(value: str) -> str:
    return f"{value[:6]}...{value[-4:]}"


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def duration_seconds(path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(res.stdout.strip())


async def synthesize(text: str, path: Path) -> None:
    await edge_tts.Communicate(text, VOICE, rate=VOICE_RATE).save(str(path))


def chrome_screenshot(url: str, path: Path, wait_ms: int = 7000) -> None:
    run(
        [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--window-size=1920,1080",
            f"--virtual-time-budget={wait_ms}",
            f"--screenshot={path}",
            url,
        ]
    )


def fetch_json(url: str) -> dict:
    request = Request(url, headers={"user-agent": "Mozilla/5.0 BountyOps demo renderer"})
    with urlopen(request, timeout=12) as response:
        return json.loads(response.read().decode("utf-8"))


def render_explorer_capture(title: str, network: str, url: str, data: dict, expected_hash: str) -> str:
    fields = [
        ("Hash", data.get("hash")),
        ("Result", data.get("result") or data.get("status")),
        ("Block", data.get("block_number")),
        ("Confirmations", data.get("confirmations")),
        ("Method", data.get("method")),
        ("From", (data.get("from") or {}).get("hash")),
        ("To", (data.get("to") or {}).get("hash")),
    ]
    rows = "\n".join(
        f"<div class='row'><span>{html.escape(label)}</span><code>{html.escape(str(value or ''))}</code></div>"
        for label, value in fields
    )
    raw = json.dumps(
        {
            "hash": data.get("hash"),
            "result": data.get("result"),
            "status": data.get("status"),
            "block_number": data.get("block_number"),
            "confirmations": data.get("confirmations"),
            "method": data.get("method"),
            "transaction_types": data.get("transaction_types"),
        },
        indent=2,
    )
    verified = "MATCH" if data.get("hash", "").lower() == expected_hash.lower() else "CHECK HASH"
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}body{{margin:0;width:1920px;height:1080px;background:#f7f9fc;color:#111827;font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}
.bar{{height:72px;background:#101827;color:#eef5ff;display:flex;align-items:center;justify-content:space-between;padding:0 42px}}
.brand{{font-size:25px;font-weight:900}}.url{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:15px;color:#a7b5c9}}
.wrap{{padding:38px 56px}}.pill{{display:inline-block;border:1px solid #c8d1df;border-radius:999px;padding:9px 13px;color:#536175;font-weight:800;text-transform:uppercase;letter-spacing:.13em;font-size:13px}}
h1{{font-size:48px;margin:18px 0 10px}}.network{{color:#536175;font-size:22px;margin-bottom:24px}}
.grid{{display:grid;grid-template-columns:1fr 560px;gap:28px}}.card{{background:white;border:1px solid #d8e0ec;border-radius:10px;box-shadow:0 16px 50px rgba(15,23,42,.08);padding:24px}}
.row{{display:grid;grid-template-columns:170px 1fr;gap:22px;border-bottom:1px solid #e5ebf3;padding:16px 0;font-size:19px}}.row:last-child{{border-bottom:0}}
.row span{{color:#667085;font-weight:800}}code{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;overflow-wrap:anywhere;color:#0f172a}}
.ok{{color:#079455;font-size:30px;font-weight:1000}}pre{{white-space:pre-wrap;font-size:18px;line-height:1.38;background:#0f172a;color:#dbeafe;border-radius:8px;padding:18px;margin:0}}
</style></head><body>
<div class="bar"><div class="brand">Blockscout Explorer</div><div class="url">{html.escape(url)}</div></div>
<main class="wrap"><span class="pill">Real public explorer data</span><h1>{html.escape(title)}</h1><div class="network">{html.escape(network)} · hash verification: <span class="ok">{verified}</span></div>
<section class="grid"><div class="card">{rows}</div><div class="card"><pre>{html.escape(raw)}</pre></div></section></main>
</body></html>"""


def capture_explorers() -> None:
    source = fetch_json(EXPLORERS["source"])
    credit = fetch_json(EXPLORERS["credit"])
    (OUT / "source_explorer.json").write_text(json.dumps(source, indent=2))
    (OUT / "credit_explorer.json").write_text(json.dumps(credit, indent=2))
    source_html = OUT / "source_explorer_capture.html"
    credit_html = OUT / "credit_explorer_capture.html"
    source_html.write_text(
        render_explorer_capture(
            "Sepolia source transaction",
            "Ethereum Sepolia",
            EXPLORERS["source"],
            source,
            EVIDENCE["source_tx"],
        )
    )
    credit_html.write_text(
        render_explorer_capture(
            "Creditcoin verification transaction",
            "Creditcoin Testnet",
            EXPLORERS["credit"],
            credit,
            EVIDENCE["credit_tx"],
        )
    )
    chrome_screenshot(source_html.as_uri(), OUT / "source_explorer.png", wait_ms=1000)
    chrome_screenshot(credit_html.as_uri(), OUT / "credit_explorer.png", wait_ms=1000)


def stages_html(active: int) -> str:
    rows: list[str] = []
    for idx, (role, title, subtitle, proof) in enumerate(STAGES):
        state = "done" if idx < active else ""
        if idx == active:
            state = "active"
        if active >= len(STAGES):
            state = "done"
        blocked = " blocked" if role == "BLOCKED" and idx == active else ""
        rows.append(
            f"""
            <div class="stage {state}{blocked}">
              <div class="role">{html.escape(role)}</div>
              <div class="icon">{idx + 1}</div>
              <div><div class="stage-title">{html.escape(title)}</div><div class="stage-sub">{html.escape(subtitle)}</div></div>
              <div class="proof">{html.escape(proof)}</div>
            </div>
            """
        )
        if idx < len(STAGES) - 1:
            rows.append('<div class="arrow">↓</div>')
    return "\n".join(rows)


def evidence_panel() -> str:
    return f"""
    <div class="panel">
      <div class="eyebrow">Explorer-verifiable evidence</div>
      <div class="kv"><span>TrustGate</span><span class="hash">{short(EVIDENCE["trust_gate"])}</span></div>
      <div class="kv"><span>Source tx</span><span class="hash">{short(EVIDENCE["source_tx"])}</span></div>
      <div class="kv"><span>Creditcoin tx</span><span class="hash">{short(EVIDENCE["credit_tx"])}</span></div>
      <div class="kv"><span>EvidenceAccepted</span><span class="ok">confirmed</span></div>
      <div class="kv"><span>Creditcoin block</span><span class="hash">{EVIDENCE["credit_block"]}</span></div>
      <div class="kv"><span>CROO delivery</span><span class="hash">{short(EVIDENCE["delivery"])}</span></div>
      <div class="kv"><span>Status</span><span class="ok">accepted</span></div>
    </div>
    """


def base_css() -> str:
    return """
*{box-sizing:border-box}
body{
  margin:0;width:1920px;height:1080px;overflow:hidden;color:#f3f7ff;
  background:radial-gradient(circle at 52% -16%,rgba(88,166,255,.24),transparent 33%),linear-gradient(180deg,#080b12,#05060a);
  font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
}
.shell{padding:54px 70px}
.eyebrow{font-size:19px;text-transform:uppercase;letter-spacing:.18em;color:#8d9bb3;font-weight:900}
.top{display:grid;grid-template-columns:1fr auto;gap:36px;align-items:start}
.small-label{font-size:15px;color:#95a4ba;border:1px solid #243047;background:#0e1320;border-radius:999px;padding:10px 14px}
h1{font-size:76px;line-height:.94;margin:16px 0 14px;letter-spacing:0}
.core{font-size:31px;line-height:1.32;color:#c9d5e8;max-width:1150px;margin:0}
.hero{display:grid;grid-template-columns:1fr 560px;gap:26px;margin-top:34px}
.flow,.panel{background:rgba(14,19,32,.94);border:1px solid #243047;border-radius:8px;padding:24px}
.flow{height:760px}
.stage{display:grid;grid-template-columns:148px 45px 1fr 160px;align-items:center;gap:17px;min-height:72px;padding:10px 14px;border:1px solid transparent;border-radius:8px;opacity:.34}
.stage.done,.stage.active{opacity:1}
.stage.active{background:linear-gradient(90deg,rgba(88,166,255,.20),rgba(89,240,167,.10));border-color:#58a6ff}
.stage.blocked{background:linear-gradient(90deg,rgba(255,209,102,.24),rgba(255,107,107,.15));border-color:#ffd166}
.role{font-size:16px;letter-spacing:.15em;text-transform:uppercase;color:#9fb1c9;font-weight:950}
.icon{width:45px;height:45px;border-radius:50%;display:grid;place-items:center;background:#1b2638;border:1px solid #34425b;color:#b8c6da;font-weight:1000}
.done .icon,.active .icon{background:rgba(89,240,167,.14);border-color:#59f0a7;color:#59f0a7}
.blocked .icon{background:rgba(255,209,102,.15);border-color:#ffd166;color:#ffd166}
.stage-title{font-size:31px;font-weight:1000}
.stage-sub{font-size:18px;color:#97a7bd;margin-top:4px}
.proof{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:17px;color:#ecf3ff;text-align:right}
.arrow{height:18px;margin-left:205px;color:#41506a;font-size:24px;line-height:18px}
.panel{margin-bottom:18px}
.big{font-size:43px;font-weight:1000;margin:10px 0;color:#ffd166}
.callout{font-size:25px;line-height:1.3;color:#d7e2f3;margin:0}
.kv{display:grid;grid-template-columns:170px 1fr;gap:14px;padding:13px 0;border-bottom:1px solid rgba(36,48,71,.8);font-size:18px}
.kv:last-child{border-bottom:0}.kv span:first-child{color:#91a1b8}.hash{font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
.ok{color:#59f0a7;font-weight:1000}.mini{font-size:18px;color:#8796ad;line-height:1.35}
.mega{height:100vh;display:grid;place-items:center;text-align:center;padding:90px}
.mega h1{font-size:98px;max-width:1450px;margin:0 auto 34px}
.mega h2{font-size:38px;color:#c9d5e8;margin:0}
.warning{font-size:88px;line-height:1;font-weight:1000;color:#ffd166;margin:0 0 22px;text-shadow:0 0 34px rgba(255,209,102,.22)}
.authorized{font-size:82px;line-height:1;font-weight:1000;color:#59f0a7;margin:0 0 24px;text-shadow:0 0 34px rgba(89,240,167,.22)}
.outcome{font-size:64px;line-height:1.12;font-weight:1000;color:#59f0a7;margin:0 0 24px}
.explorer-wrap{padding:42px 56px}
.browser{height:760px;border-radius:10px;border:1px solid #34425b;overflow:hidden;background:#fff;box-shadow:0 24px 90px rgba(0,0,0,.45)}
.browser img{width:100%;height:100%;object-fit:cover;object-position:top left;filter:saturate(.94) contrast(1.02)}
.browser-label{display:grid;grid-template-columns:1fr auto;gap:20px;align-items:end;margin-bottom:20px}
.browser-label h1{font-size:52px;margin:6px 0 0}
.tx{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;color:#dbe8ff;font-size:18px}
.final{height:100vh;display:grid;grid-template-columns:1fr 1.1fr;gap:60px;align-items:center;padding:78px}
.stack{font-size:48px;font-weight:1000;line-height:1.45}
.stack .down{color:#58a6ff;font-size:42px}
.close{font-size:54px;line-height:1.14;font-weight:1000}
"""


def render_dashboard(slide: dict) -> str:
    active = int(slide["active"])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{base_css()}</style></head>
<body><main class="shell">
  <section class="top">
    <div>
      <div class="eyebrow">CROO × ATTESTCOIN × CREDITCOIN</div>
      <h1>BountyOps Verified Execution</h1>
      <p class="core">A CROO worker refuses to execute until the required external fact is cryptographically verified.</p>
    </div>
    <div class="small-label">Replay of a completed real E2E execution</div>
  </section>
  <section class="hero">
    <div class="flow">{stages_html(active)}</div>
    <aside>
      <div class="panel"><div class="eyebrow">{html.escape(slide["kicker"])}</div><div class="big">{html.escape(slide["headline"])}</div><p class="callout">{html.escape(slide["callout"])}</p></div>
      {evidence_panel()}
    </aside>
  </section>
</main></body></html>"""


def render_slide(slide: dict) -> str:
    kind = slide["kind"]
    if kind == "opening":
        return f"""<!doctype html><html><head><meta charset="utf-8"><style>{base_css()}</style></head>
<body><section class="mega"><div><div class="eyebrow">BountyOps Verified Execution</div><h1>PAID ORDERS SHOULD NOT MEAN BLIND EXECUTION.</h1><h2>BountyOps Verified Execution for CROO</h2></div></section></body></html>"""
    if kind == "blocked":
        return f"""<!doctype html><html><head><meta charset="utf-8"><style>{base_css()}</style></head>
<body><main class="shell"><section class="top"><div><div class="eyebrow">Trust boundary</div><h1>BountyOps Verified Execution</h1></div><div class="small-label">Replay of a completed real E2E execution</div></section>
<section class="hero"><div class="flow">{stages_html(int(slide["active"]))}</div><aside><div class="panel"><div class="warning">EXECUTION BLOCKED</div><p class="callout">Waiting for cryptographic evidence.</p></div>{evidence_panel()}</aside></section></main></body></html>"""
    if kind == "authorized":
        return f"""<!doctype html><html><head><meta charset="utf-8"><style>{base_css()}</style></head>
<body><main class="shell"><section class="top"><div><div class="eyebrow">Verified Execution</div><h1>BLOCKED → EvidenceAccepted → VERIFIED</h1></div><div class="small-label">Replay of a completed real E2E execution</div></section>
<section class="hero"><div class="flow">{stages_html(int(slide["active"]))}</div><aside><div class="panel"><div class="authorized">EXECUTION AUTHORIZED ✓</div><p class="callout">Creditcoin receipt is confirmed, successful, and bound to the CROO order.</p></div>{evidence_panel()}</aside></section></main></body></html>"""
    if kind == "delivered":
        return f"""<!doctype html><html><head><meta charset="utf-8"><style>{base_css()}</style></head>
<body><main class="shell"><section class="top"><div><div class="eyebrow">Business outcome</div><h1>Verified work, accepted delivery.</h1></div><div class="small-label">Replay of a completed real E2E execution</div></section>
<section class="hero"><div class="flow">{stages_html(int(slide["active"]))}</div><aside><div class="panel"><div class="outcome">BOUNTYOPS EXECUTED ✓<br>CROO DELIVERY ACCEPTED ✓</div><p class="callout">The video ends on the outcome: the verified order was delivered and accepted.</p></div>{evidence_panel()}</aside></section></main></body></html>"""
    if kind == "explorer":
        image = (OUT / str(slide["image"])).as_uri()
        return f"""<!doctype html><html><head><meta charset="utf-8"><style>{base_css()}</style></head>
<body><main class="explorer-wrap"><div class="browser-label"><div><div class="eyebrow">{html.escape(slide["kicker"])}</div><h1>{html.escape(slide["headline"])}</h1></div><div class="tx">{html.escape(short(slide["callout"]))}</div></div><div class="browser"><img src="{image}" alt="real explorer capture"></div></main></body></html>"""
    if kind == "final":
        return f"""<!doctype html><html><head><meta charset="utf-8"><style>{base_css()}</style></head>
<body><section class="final"><div class="stack">CROO<br><span class="down">↓</span><br>Trust Policy<br><span class="down">↓</span><br>Attestcoin / Creditcoin<br><span class="down">↓</span><br>Verified Execution<br><span class="down">↓</span><br>BountyOps</div><div><div class="eyebrow">Closing</div><div class="close">Autonomous agents can work.<br>Verified Execution lets them prove reality before they act.</div></div></section></body></html>"""
    return render_dashboard(slide)


def make_segment(idx: int, slide: dict) -> Path:
    html_path = OUT / f"v2_slide_{idx:02d}.html"
    image_path = OUT / f"v2_slide_{idx:02d}.png"
    audio_path = OUT / f"v2_audio_{idx:02d}.mp3"
    segment_path = OUT / f"v2_segment_{idx:02d}.mp4"
    html_path.write_text(render_slide(slide))
    chrome_screenshot(html_path.as_uri(), image_path, wait_ms=1000)
    asyncio.run(synthesize(slide["narration"], audio_path))
    segment_duration = max(float(slide["min_duration"]), duration_seconds(audio_path) + 0.35)
    run(
        [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-t",
            f"{segment_duration:.3f}",
            "-i",
            str(image_path),
            "-i",
            str(audio_path),
            "-vf",
            "scale=1920:1080,format=yuv420p",
            "-r",
            str(FPS),
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-c:a",
            "aac",
            "-shortest",
            str(segment_path),
        ]
    )
    return segment_path


def render_contact_sheet(video: Path, duration: float) -> None:
    image_names = [
        "v2_slide_01.png",
        "v2_slide_02.png",
        "v2_slide_03.png",
        "v2_slide_04.png",
        "source_explorer.png",
        "v2_slide_06.png",
        "credit_explorer.png",
        "v2_slide_08.png",
        "v2_slide_09.png",
        "v2_slide_10.png",
        "v2_slide_03.png",
        "v2_slide_09.png",
    ]
    cells = "\n".join(
        f"<div class='cell'><img src='{(OUT / name).as_uri()}'></div>" for name in image_names
    )
    sheet_html = OUT / "v2_contact_sheet.html"
    sheet_png = OUT / "v2_contact_sheet.png"
    sheet_html.write_text(
        f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}body{{margin:0;width:1920px;height:810px;background:#05070c;display:grid;grid-template-columns:repeat(4,480px);grid-template-rows:repeat(3,270px);gap:0}}
.cell{{width:480px;height:270px;overflow:hidden;border:1px solid #111827;background:#05070c}}
img{{width:100%;height:100%;object-fit:cover}}
</style></head><body>{cells}</body></html>"""
    )
    chrome_screenshot(sheet_html.as_uri(), sheet_png, wait_ms=1000)
    run(["ffmpeg", "-y", "-i", str(sheet_png), "-frames:v", "1", str(CONTACT)])


def main() -> int:
    if not CHROME.exists():
        raise SystemExit(f"Google Chrome not found at {CHROME}")
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is required")
    OUT.mkdir(parents=True, exist_ok=True)
    capture_explorers()
    segments = [make_segment(idx, slide) for idx, slide in enumerate(SLIDES, start=1)]
    concat = OUT / "v2_segments.txt"
    concat.write_text("".join(f"file '{segment.name}'\n" for segment in segments))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", "-movflags", "+faststart", str(V2)])
    duration = duration_seconds(V2)
    render_contact_sheet(V2, duration)
    metadata = {
        "video": str(V2),
        "contact_sheet": str(CONTACT),
        "duration_seconds": duration,
        "resolution": "1920x1080",
        "voice": VOICE,
        "voice_rate": VOICE_RATE,
        "real_evidence": EVIDENCE,
        "explorer_captures": EXPLORERS,
        "note": "V2 visual replay of completed real E2E; no new transactions are submitted.",
    }
    (OUT / "metadata_v2.json").write_text(json.dumps(metadata, indent=2))
    print(V2)
    print(CONTACT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
