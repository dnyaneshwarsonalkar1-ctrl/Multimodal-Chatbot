"""
Report Generator — Builds structured JSON + Markdown reports from investigation results.
Optionally generates PDF via reportlab.
"""

import os
import json
from typing import Dict, Any, Optional


class ReportGenerator:
    """Generates investigation reports in multiple formats."""

    @staticmethod
    def build_report(investigation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Builds the final structured report dict for API response and UI rendering.
        """
        platform = investigation.get("platform", "unknown")
        url = investigation.get("original_url", "")
        author = investigation.get("author", "")
        title = investigation.get("title", "")
        description = investigation.get("description", "")
        requires_upload = investigation.get("requires_upload", True)
        download_note = investigation.get("download_note", "")

        claims_data = investigation.get("claims_data", {})
        verification = investigation.get("verification", {})
        deepfake = investigation.get("deepfake_assessment", {})
        visual_forensics = investigation.get("visual_forensics", {})
        temporal = investigation.get("temporal_analysis", {})
        video_meta = investigation.get("video_metadata")
        transcript = investigation.get("transcript", "")
        ocr_text = investigation.get("combined_ocr_text", "")
        keyframes = investigation.get("keyframes", [])
        keyframes_count = investigation.get("keyframes_count", 0)

        # Trust Map scores (0–100)
        trust_map = ReportGenerator._compute_trust_map(
            verification=verification,
            deepfake=deepfake,
            visual_forensics=visual_forensics,
        )

        # Build timeline events (compact, no raw bytes)
        timeline_events = []
        for t in temporal.get("timeline", []):
            timeline_events.append({
                "frame_index": t.get("frame_index"),
                "timestamp": t.get("timestamp"),
                "timestamp_display": t.get("timestamp_display", ""),
                "is_scene_change": t.get("is_scene_change", False),
                "faces": t.get("faces", 0),
                "sharpness": t.get("sharpness"),
                "ocr_text": t.get("ocr_text", ""),
                "frame_b64": t.get("frame_b64", ""),
            })

        # Thumbnail previews (up to 6 frames, without raw bytes)
        thumbnails = [
            {
                "timestamp": kf.get("timestamp", 0),
                "b64": kf.get("base64", ""),
                "sharpness": kf.get("sharpness"),
            }
            for kf in keyframes[:6]
            if kf.get("base64")
        ]

        # Source links from verification
        source_links = verification.get("source_links", [])

        report = {
            "version": "3.0",
            "platform_info": {
                "platform": platform,
                "original_url": url,
                "media_id": investigation.get("media_id", ""),
                "author": author,
                "title": title,
                "description": description,
                "retrieved_at": investigation.get("retrieved_at", ""),
                "requires_upload": requires_upload,
                "download_status": investigation.get("download_status", ""),
                "download_note": download_note,
            },
            "video_info": {
                "duration_seconds": video_meta.get("duration_seconds") if video_meta else None,
                "resolution": video_meta.get("resolution") if video_meta else "N/A",
                "fps": video_meta.get("fps") if video_meta else None,
                "aspect_ratio": video_meta.get("aspect_ratio") if video_meta else "N/A",
                "keyframes_analyzed": keyframes_count,
            },
            "content_extraction": {
                "transcript": transcript[:2000] if transcript else "",
                "transcript_method": investigation.get("transcript_method", "none"),
                "ocr_text": ocr_text[:1000] if ocr_text else "",
                "audio_status": investigation.get("audio_status", ""),
            },
            "claims": {
                "primary_claim": claims_data.get("primary_claim", "No specific factual claim identified."),
                "main_topic": claims_data.get("main_topic", "Unknown"),
                "all_claims": claims_data.get("claims", []),
                "entities": claims_data.get("entities", {}),
                "is_news_claim": claims_data.get("is_news_claim", False),
                "extraction_method": claims_data.get("extraction_method", "none"),
            },
            "news_verification": {
                "verdict": verification.get("verdict", "Unverified"),
                "verdict_badge": verification.get("verdict_badge", "slate"),
                "explanation": verification.get("explanation", ""),
                "supporting_evidence": verification.get("supporting_evidence", []),
                "contradicting_evidence": verification.get("contradicting_evidence", []),
                "source_links": source_links,
                "analysis_method": verification.get("analysis_method", ""),
                "search_queries": verification.get("search_queries_used", []),
            },
            "media_authenticity": {
                "result": deepfake.get("result", "Inconclusive"),
                "result_badge": deepfake.get("result_badge", "slate"),
                "summary": deepfake.get("summary", ""),
                "signals_detected": deepfake.get("signals_detected", []),
                "limitations": deepfake.get("limitations", []),
                "frames_analyzed": deepfake.get("frames_analyzed", 0),
                "consistency_score": deepfake.get("consistency_score"),
                "edits_detected": deepfake.get("edits_detected", 0),
                "method": deepfake.get("method", ""),
            },
            "visual_forensics_summary": {
                "avg_sharpness": visual_forensics.get("avg_sharpness"),
                "sharpness_variance": visual_forensics.get("sharpness_variance"),
                "suspicion_points": visual_forensics.get("suspicion_points", 0),
                "signals": visual_forensics.get("signals", []),
                "disclaimer": visual_forensics.get("disclaimer", ""),
            },
            "trust_map": trust_map,
            "evidence_timeline": timeline_events,
            "thumbnails": thumbnails,
            "analysis_duration_seconds": investigation.get("analysis_duration_seconds", 0),
        }

        return report

    @staticmethod
    def _compute_trust_map(
        verification: Dict,
        deepfake: Dict,
        visual_forensics: Dict,
    ) -> Dict[str, Any]:
        """
        Computes 3-axis Nova Trust Map scores.
        Each score is 0–100 or None if insufficient data.
        """
        # Media Integrity (from visual forensics + deepfake)
        suspicion = visual_forensics.get("suspicion_points", 0)
        consistency = deepfake.get("consistency_score")
        frames = deepfake.get("frames_analyzed", 0)

        if frames == 0:
            media_integrity = None
            media_note = "No video frames available. Upload video for media integrity assessment."
        else:
            # Base score 100, deduct for suspicion signals
            base = max(0, 100 - suspicion * 15)
            if consistency is not None:
                media_integrity = int((base + consistency) / 2)
            else:
                media_integrity = base
            media_note = f"Based on {frames} frame(s) analyzed using heuristic visual signals."

        # Claim Integrity (from news verification)
        verdict = verification.get("verdict", "Unverified")
        supporting = len(verification.get("supporting_evidence", []))
        contradicting = len(verification.get("contradicting_evidence", []))
        sources = len(verification.get("source_links", []))

        if verdict == "Supported":
            claim_integrity = min(100, 60 + sources * 10 + supporting * 5)
            claim_note = "Claim appears supported by web search evidence."
        elif verdict == "Contradicted":
            claim_integrity = max(0, 20 - contradicting * 5)
            claim_note = "Claim appears contradicted by web search evidence."
        elif verdict == "Not Applicable":
            claim_integrity = None
            claim_note = "No verifiable factual claim identified."
        else:
            claim_integrity = None
            claim_note = "Claim could not be verified with available evidence."

        # Source Integrity (platform + author credibility signals)
        source_integrity = None
        source_note = "Source integrity requires manual verification of account history and platform policies."

        return {
            "media_integrity": {
                "score": media_integrity,
                "label": ReportGenerator._score_label(media_integrity),
                "note": media_note,
            },
            "claim_integrity": {
                "score": claim_integrity,
                "label": ReportGenerator._score_label(claim_integrity),
                "note": claim_note,
            },
            "source_integrity": {
                "score": source_integrity,
                "label": "Manual Verification Required",
                "note": source_note,
            },
        }

    @staticmethod
    def _score_label(score: Optional[int]) -> str:
        if score is None:
            return "Insufficient Data"
        if score >= 75:
            return "High"
        if score >= 50:
            return "Moderate"
        if score >= 25:
            return "Low"
        return "Very Low"

    @staticmethod
    def to_markdown(report: Dict[str, Any]) -> str:
        """Generates a Markdown report from the structured report dict."""
        pi = report.get("platform_info", {})
        vi = report.get("video_info", {})
        claims = report.get("claims", {})
        verification = report.get("news_verification", {})
        auth = report.get("media_authenticity", {})
        trust = report.get("trust_map", {})

        lines = [
            "# 🔍 ReelTruth Investigation Report",
            f"**Platform:** {pi.get('platform', 'Unknown').title()}",
            f"**URL/Source:** {pi.get('original_url', 'N/A')}",
            f"**Author:** {pi.get('author', 'Unknown')}",
            f"**Retrieved:** {pi.get('retrieved_at', 'N/A')}",
            "",
            "---",
            "",
            "## 📋 Content Summary",
            f"**Topic:** {claims.get('main_topic', 'Unknown')}",
            f"**Primary Claim:** {claims.get('primary_claim', 'None identified')}",
            "",
        ]

        if vi.get("duration_seconds"):
            lines += [
                "## 🎬 Video Information",
                f"- Duration: {vi.get('duration_seconds')}s",
                f"- Resolution: {vi.get('resolution', 'N/A')}",
                f"- FPS: {vi.get('fps', 'N/A')}",
                f"- Frames analyzed: {vi.get('keyframes_analyzed', 0)}",
                "",
            ]

        v = verification.get("verdict", "Unverified")
        emoji = {"Supported": "✅", "Contradicted": "❌", "Unverified": "❓", "Not Applicable": "⬜"}.get(v, "❓")
        lines += [
            f"## {emoji} News Verification: {v}",
            verification.get("explanation", "No explanation available."),
        ]
        if verification.get("supporting_evidence"):
            lines.append("\n**Supporting Evidence:**")
            for e in verification["supporting_evidence"][:3]:
                lines.append(f"- {e}")
        if verification.get("contradicting_evidence"):
            lines.append("\n**Contradicting Evidence:**")
            for e in verification["contradicting_evidence"][:3]:
                lines.append(f"- {e}")
        if verification.get("source_links"):
            lines.append("\n**Sources:**")
            for s in verification["source_links"][:5]:
                lines.append(f"- [{s.get('title', 'Source')}]({s.get('url', '#')})")
        lines.append("")

        a = auth.get("result", "Inconclusive")
        lines += [
            f"## 🤖 Media Authenticity: {a}",
            auth.get("summary", ""),
        ]
        if auth.get("signals_detected"):
            lines.append("\n**Signals:**")
            for s in auth["signals_detected"][:5]:
                lines.append(f"- {s}")
        if auth.get("limitations"):
            lines.append("\n**Analysis Limitations:**")
            for lim in auth["limitations"][:3]:
                lines.append(f"- {lim}")
        lines.append("")

        mi = trust.get("media_integrity", {})
        ci = trust.get("claim_integrity", {})
        lines += [
            "## 🗺️ Nova Trust Map",
            f"- **Media Integrity:** {mi.get('label', 'N/A')} ({mi.get('score', 'N/A')}/100) — {mi.get('note', '')}",
            f"- **Claim Integrity:** {ci.get('label', 'N/A')} ({ci.get('score', 'N/A')}/100) — {ci.get('note', '')}",
            f"- **Source Integrity:** Manual verification required.",
            "",
            "---",
            "*⚠️ NOVA AI ReelTruth provides evidence-based analysis. Results are not legal proof. Exercise critical judgment.*",
        ]

        return "\n".join(lines)

    @staticmethod
    def generate_pdf(report: Dict[str, Any], output_path: str) -> Optional[str]:
        """Generates a PDF report using reportlab."""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.units import cm

            doc = SimpleDocTemplate(output_path, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []

            pi = report.get("platform_info", {})
            claims = report.get("claims", {})
            verification = report.get("news_verification", {})
            auth = report.get("media_authenticity", {})

            story.append(Paragraph("NOVA AI ReelTruth Investigation Report", styles["Title"]))
            story.append(Spacer(1, 0.5 * cm))

            story.append(Paragraph(f"Platform: {pi.get('platform', 'Unknown').title()}", styles["Normal"]))
            story.append(Paragraph(f"URL: {pi.get('original_url', 'N/A')}", styles["Normal"]))
            story.append(Paragraph(f"Author: {pi.get('author', 'Unknown')}", styles["Normal"]))
            story.append(Spacer(1, 0.5 * cm))

            story.append(Paragraph("Primary Claim", styles["Heading2"]))
            story.append(Paragraph(claims.get("primary_claim", "None identified"), styles["Normal"]))
            story.append(Spacer(1, 0.5 * cm))

            story.append(Paragraph(f"News Verification: {verification.get('verdict', 'Unverified')}", styles["Heading2"]))
            story.append(Paragraph(verification.get("explanation", "No explanation available."), styles["Normal"]))
            story.append(Spacer(1, 0.5 * cm))

            story.append(Paragraph(f"Media Authenticity: {auth.get('result', 'Inconclusive')}", styles["Heading2"]))
            story.append(Paragraph(auth.get("summary", ""), styles["Normal"]))
            story.append(Spacer(1, 1 * cm))

            story.append(Paragraph(
                "⚠️ NOVA AI ReelTruth provides evidence-based analysis. Results are not legal proof.",
                styles["Italic"]
            ))

            doc.build(story)
            return output_path
        except ImportError:
            return None
        except Exception as e:
            print(f"[ReportGenerator] PDF error: {e}")
            return None
