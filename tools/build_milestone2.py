"""Build the Week 2 course progress document from verified local run evidence."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from docx.oxml.ns import qn


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "deliverables" / "Football_Engine_Project_Milestone_2.docx"


def add_bullet(document: Document, text: str) -> None:
    document.add_paragraph(text, style="List Bullet")


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(.75)
    section.bottom_margin = Inches(.7)
    section.left_margin = Inches(.85)
    section.right_margin = Inches(.85)
    styles = doc.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(10)
    styles["Normal"].paragraph_format.space_after = Pt(6)
    for name, size in [("Title", 19), ("Heading 1", 12), ("Heading 2", 10.5)]:
        styles[name].font.name = "Aptos Display" if name == "Title" else "Aptos"
        styles[name].font.size = Pt(size)
        styles[name].font.color.rgb = RGBColor(0, 0, 0)
        styles[name].font.bold = name != "Title"
        styles[name].paragraph_format.space_before = Pt(12 if name != "Title" else 0)
        styles[name].paragraph_format.space_after = Pt(4)
    title_ppr = styles["Title"].element.get_or_add_pPr()
    for border in title_ppr.findall(qn("w:pBdr")):
        title_ppr.remove(border)
    title = doc.add_paragraph(style="Title")
    title.add_run("Football Engine Project Milestone 2")
    doc.add_paragraph("Ramakrishna Saravanan  |  Individual project  |  November 18, 2026")

    doc.add_heading("Project Progress", level=1)
    progress = [
        "My design problem is to make off-ball movement easier to inspect in match footage. A coach or learner can miss a change in defensive shape while following the ball, especially when players are far from the camera. My first milestone proposed a pitch view and simple width and depth measures. I narrowed the immediate implementation to a reliable player-tracking baseline because any tactical measure depends on trustworthy positions. This is consistent with work on space creation in football, but the current prototype describes visible movement rather than inferring tactical intent.",
        "I created a Python repository and a reproducible sequence pipeline using SoccerNet Tracking 2023, a pretrained YOLO11n person detector, and ByteTrack. The pipeline reads numbered frames and metadata, checks ground-truth boxes without feeding them into prediction, assigns shot-local track IDs, and exports an annotated MP4, timestamped box and footpoint CSVs, a frame map, and a run summary. It resets tracking at declared camera cuts. A separate optional module projects footpoints onto a pitch from manually entered field correspondences, accepts manually verified defensive-unit labels, and computes visible width and depth. A review interface pairs a selected video frame with its exported tracks and any valid pitch measurements.",
        "I tested the pipeline on three ten-second clips (250 frames each) from different SoccerNet games on my RTX 4060 laptop. The kickoff clip SNMOT-060 produced 3,609 track rows at 8.40 processing frames per second; the sparse goal-area clip SNMOT-098 produced 1,944 rows at 8.55 fps; the crowded set-piece clip SNMOT-152 produced 4,339 rows at 7.34 fps. These are processing and export counts, not tracking-accuracy scores. On the same first 100 frames of SNMOT-060, I also ran 640- and 960-pixel ByteTrack settings and a 960-pixel BoT-SORT comparison. Their timing includes warm-up and rendering, so it does not establish a fair speed ranking yet.",
        "Visual inspection shows that the output is reviewable, but it also exposes limitations. A general person detector can include sideline personnel, and crowded overlaps can hide a player or break an ID. Camera pans make pixel displacement unsuitable as physical movement. The kickoff clip pans within ten seconds, so I have not reported pitch width or depth from it; that would require checked calibration across the pan. I have not run formal HOTA or IDF1 evaluation, verified defender labels, or tested the interface with a coach or differently abled user. Next I will review more evenly spaced frames, log missed people and switches, identify a stable shot for calibration, and choose one measured improvement before the November 24 demo. I will keep raw predictions separate from any manual correction."
    ]
    for paragraph in progress:
        doc.add_paragraph(paragraph)

    doc.add_heading("Updated Timeline and Tasks", level=1)
    add_bullet(doc, "Week 2, Nov 17–23: Finish error review, settings comparison, and stable-shot calibration check. Deliver three annotated clips, CSVs, run summaries, an error log, and a 3–5 minute demo draft.")
    add_bullet(doc, "Week 3, Nov 24–30: Post the demo Nov 24, collect class feedback, improve the most important failure, and attempt human-only evaluation if time permits. Deliver feedback notes and a controlled result or checked tactical example.")
    add_bullet(doc, "Final, Dec 1–4: Freeze code and settings, finish the 4–6 page paper, and revise the demo and accessibility notes.")

    doc.add_page_break()
    doc.add_heading("Conference Paper Outline", level=1)
    add_bullet(doc, "Abstract and keywords: a visible-player tracking tool for clip review, with claims limited to the evidence collected.")
    add_bullet(doc, "Introduction and related work: off-ball visibility, SoccerNet Tracking, ByteTrack, and the gap between raw video and reviewable positions.")
    add_bullet(doc, "Solution: data ingestion, detection, association, shot boundaries, exports, review view, and optional calibrated pitch measurements.")
    add_bullet(doc, "Design process and preliminary evaluation: three contrasting clips, controlled settings, visual error review, and any later human-only tracking scores.")
    add_bullet(doc, "Conclusion and future work: limits from occlusion, pans, partial field coverage, team identity, and possible event or xG alignment after the baseline is reliable.")

    doc.add_heading("Presentation Video Talking Points", level=1)
    add_bullet(doc, "Show the original clip, then the same frames with boxes, track IDs, and trails.")
    add_bullet(doc, "Explain the three output files that make a run reproducible: video, tracks CSV, and run summary.")
    add_bullet(doc, "Compare kickoff, sparse goal-area, and crowded set-piece conditions; name visible errors without claiming measured accuracy.")
    add_bullet(doc, "Show the pitch view only if field mapping and defender labels pass visual checks; close with the next test.")

    doc.add_heading("Accessibility and Inclusive Review", level=1)
    doc.add_paragraph("The intended audience may include people with low vision, color-vision differences, hearing differences, or motor disabilities. The review view should not rely on box color alone: IDs and team labels need readable text, and the exported CSV should provide the same positions in a nonvisual form. I will check contrast and allow pause, frame stepping, and adjustable playback; the final video should include captions and a transcript. Keyboard navigation and a text summary of each marked moment need testing before I claim accessibility. If a differently abled reviewer is available, I will ask them to locate one shape change and note barriers; I will report that feedback separately from technical tracking performance. This responds to the course prompt to consider differently abled people, including the Patrick Carrington lecture, without treating one interface setting as proof of inclusive design.")

    doc.add_heading("References", level=1)
    doc.add_paragraph("Cioppa et al. 2022. SoccerNet-Tracking: Multiple Object Tracking Dataset and Benchmark in Soccer Videos. CVPR Workshops.")
    doc.add_paragraph("Zhang et al. 2022. ByteTrack: Multi-Object Tracking by Associating Every Detection Box. ECCV.")
    doc.add_paragraph("Fernández and Bornn. 2018. Wide Open Spaces: A Statistical Technique for Measuring Space Creation in Professional Soccer. MIT Sloan Sports Analytics Conference.")

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Football Engine  |  Project Milestone 2")
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
