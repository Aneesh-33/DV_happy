"""Narrated walkthrough of the Python sales dashboard."""

from __future__ import annotations

import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "video"
PAGE = (ROOT / "outputs" / "retail_dashboard.html").resolve().as_uri()

PARTS = [
    (
        "overview.png",
        PAGE,
        "This is the sales review for the commercial director. The file is the Online Retail II extract from 1 December 2009 to 9 December 2010. "
        "The sales cohort is 504,730 lines, 20,951 invoices, and sales revenue of 10.27 million pounds. "
        "The filters are market, country, month, and whether a customer ID was recorded. "
        "Every tile is recomputed for the invoices still in view. The basket is sales revenue divided by invoices.",
    ),
    (
        "overseas.png",
        PAGE + "?market=Overseas",
        "The main finding is a basket finding, not a line-count finding. "
        "The United Kingdom is 92.45 percent of sales lines and 85.79 percent of sales revenue, and the UK basket is 456 pounds 83. "
        "This view is overseas only. There are 1,661 overseas invoices, and the overseas basket is 878 pounds 66. "
        "That is a gap of 421 pounds 83. The Netherlands is 135 invoices at 1,991 pounds. EIRE is 348 invoices at 1,094 pounds 57. "
        "The UK explains the line count. It does not explain the value of an invoice.",
    ),
    (
        "challenge.png",
        PAGE + "?market=United%20Kingdom",
        "Executive challenge. Management believes the United Kingdom drives the business, because UK lines are almost the whole file. "
        "The market filter is now the United Kingdom. The tiles show 19,290 invoices and a basket of 456 pounds 83. "
        "The comparison sentence still shows both markets, so the overseas basket of 878 pounds 66 stays on the screen. "
        "The claim fits the line count and the revenue total of 8.81 million pounds. It does not fit the basket. "
        "A plan that follows the line count will staff the UK and miss the overseas wholesale basket.",
    ),
    (
        "november.png",
        PAGE + "?month=2010-11",
        "The same file has a seasonal shape. This view is November 2010, the peak full month, at 1.46 million pounds. "
        "February 2010 is the low full month, at 551,505 pounds. "
        "December 2010 is 437,631 pounds, and the file ends on 9 December, so that month is nine days. "
        "It is not a failed Christmas. The buy is the autumn build, from September into November.",
    ),
    (
        "sensitivity.png",
        None,
        "Sensitivity. Three cleaning changes were run. "
        "Putting the exact duplicate lines back raises revenue to 10.31 million pounds. The baskets become 458 pounds 57 in the UK and 879 pounds 07 overseas. "
        "The quantity fence is 28.5 units. Those lines are 5.37 percent of sales lines and 33.93 percent of sales revenue, so they stay in the primary cohort. "
        "Removing them cuts revenue to 6.79 million pounds and the baskets to 332 pounds 37 and 508 pounds 64. "
        "Removing postage, fees and the Manual adjustment leaves a UK basket of 443 pounds 60 and an overseas basket of 878 pounds 03. "
        "None of the three reverses the comparison.",
    ),
    (
        "action.png",
        None,
        "What the commercial director can do. "
        "Keep the UK revenue base, and add an overseas wholesale desk for EIRE, the Netherlands, Germany and France, judged on basket rather than on line count. "
        "Rebuild the reorder list from merchandise revenue. The regency cakestand leads, at 169,913 pounds, and the white hanging heart leads units. "
        "Manual, at 262,590 pounds, and dotcom postage are adjustments, not products. "
        "Customer ID is missing on 14.35 percent of sales revenue, so repair that before a loyalty scheme. "
        "There is no cost in the file, December 2010 is partial, and the second year of the published series is not included.",
    ),
]


def edge_path() -> Path:
    for candidate in (
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ):
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Microsoft Edge was not found")


def font(size: int):
    for name in ("segoeui.ttf", "calibri.ttf", "arial.ttf"):
        path = Path(r"C:\Windows\Fonts") / name
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def card(path: Path, title: str, lines: list[str]) -> None:
    image = Image.new("RGB", (1440, 1080), "#f4f7f8")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1440, 140), fill="#0b2430")
    draw.text((48, 46), title, fill="white", font=font(32))
    y = 190
    for line in lines:
        draw.text((56, y), line, fill="#14323c", font=font(26))
        y += 48
    image.save(path)


def screenshot(edge: Path, dest: Path, url: str) -> None:
    if dest.exists():
        dest.unlink()
    subprocess.run(
        [str(edge), "--headless", "--disable-gpu", "--hide-scrollbars", "--window-size=1440,1200", f"--screenshot={dest}", url],
        check=True,
        timeout=90,
    )


def speak(text: str, dest: Path) -> None:
    script = OUT / "_speak.ps1"
    script.write_text(
        "\n".join([
            "Add-Type -AssemblyName System.Speech",
            "$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer",
            "$synth.Rate = -1",
            f"$synth.SetOutputToWaveFile('{dest}')",
            "$synth.Speak(@'",
            text,
            "'@)",
            "$synth.Dispose()",
        ]),
        encoding="utf-8",
    )
    subprocess.run(["powershell", "-NoProfile", "-File", str(script)], check=True, timeout=180)


def wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as handle:
        return handle.getnframes() / float(handle.getframerate())


def slide_video(png: Path, wav: Path, dest: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-loop", "1", "-i", str(png), "-i", str(wav),
            "-vf", "scale=1440:1080:force_original_aspect_ratio=decrease,pad=1440:1080:(ow-iw)/2:(oh-ih)/2:color=0xf4f7f8,format=yuv420p",
            "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "160k",
            "-shortest", "-movflags", "+faststart", str(dest),
        ],
        check=True,
        timeout=180,
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    edge = edge_path()
    card(
        OUT / "sensitivity.png",
        "Sensitivity: the overseas basket stays higher",
        [
            "Primary cohort                         UK £456.83     Overseas £878.66",
            "Exact duplicate lines put back         UK £458.57     Overseas £879.07",
            "Lines above 28.5 units removed         UK £332.37     Overseas £508.64",
            "Postage, fees and Manual removed       UK £443.60     Overseas £878.03",
            "",
            "The fence lines are 5.37% of sales lines and 33.93% of sales revenue.",
            "They stay in the primary cohort. Removing them does not reverse the gap.",
        ],
    )
    card(
        OUT / "action.png",
        "What the commercial director can do",
        [
            "1. Keep the UK revenue base. It is £8.81 million, at a £456.83 basket.",
            "2. Add a wholesale desk for EIRE, the Netherlands, Germany and France.",
            "3. Reorder the cakestand and the heart holder. Take Manual off the list.",
            "4. Read a quantity above 28.5 as a wholesale order, not as an error.",
            "5. Repair missing customer IDs before any loyalty scheme.",
            "6. Buy into September-to-November. December 2010 is nine days.",
            "",
            "No cost field. No second year. Revenue, not margin.",
        ],
    )
    clips = []
    for name, url, narration in PARTS:
        png = OUT / name
        if url:
            screenshot(edge, png, url)
        wav = OUT / (Path(name).stem + ".wav")
        speak(narration, wav)
        clip = OUT / (Path(name).stem + ".mp4")
        slide_video(png, wav, clip)
        clips.append(clip)
        print(name, f"{wav_seconds(wav):.1f}s")
    listing = OUT / "concat.txt"
    listing.write_text("".join(f"file '{clip.as_posix()}'\n" for clip in clips), encoding="utf-8")
    final = ROOT / "st20371830_DAS7000_PORT_dashboard.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(final)],
        check=True,
        timeout=120,
    )
    print("WROTE", final, final.stat().st_size)


if __name__ == "__main__":
    main()
