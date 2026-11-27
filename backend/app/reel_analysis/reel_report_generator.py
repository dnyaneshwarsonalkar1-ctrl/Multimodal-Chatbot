"""
Reel Report Generator for Instagram Reel Analyzer.
Formats the complete multi-stage analysis into standard Markdown and structured JSON.
"""

from typing import Dict, Any, List


class ReelReportGenerator:
    """Generates standardized 4-section reports for Reel verification."""

    @staticmethod
    def generate_markdown_report(report_data: Dict[str, Any]) -> str:
        """Constructs a clean, publication-ready Markdown report."""
        info = report_data.get("reel_info", {})
        news = report_data.get("news_verification", {})
        ai = report_data.get("ai_media_detection", {})
        overall = report_data.get("overall_assessment", {})

        # Verdict badges / icons
        verdict = news.get("verdict", "Unverified")
        verdict_icon = {
            "Supported": "✅",
            "Contradicted": "❌",
            "Misleading": "⚠️",
            "Unverified": "🔍"
        }.get(verdict, "ℹ️")

        ai_res = ai.get("result", "Inconclusive")
        ai_icon = {
            "Likely AI-generated": "🤖",
            "Possible manipulation": "⚠️",
            "No clear AI indicators": "📹",
            "Inconclusive": "❓"
        }.get(ai_res, "ℹ️")

        lines = []
        lines.append("# 📱 INSTAGRAM REEL ANALYSIS REPORT")
        lines.append("---")
        lines.append("")

        # 1. Reel Information
        lines.append("### 1. Reel Information")
        lines.append(f"- **Source / File**: `{info.get('source_identifier', 'Instagram Reel')}`")
        dur = info.get('duration_seconds', 0)
        dur_str = f"{dur} seconds" if isinstance(dur, (int, float)) else str(dur)
        lines.append(f"- **Video Duration**: {dur_str} ({info.get('resolution', 'N/A')}, {info.get('aspect_ratio', 'N/A')})")
        lines.append(f"- **Main Topic**: **{info.get('main_topic', 'N/A')}**")
        lines.append(f"- **Extracted Transcript / Content**:")
        transcript = info.get('transcript', '').strip()
        if transcript:
            lines.append(f"> {transcript}")
        else:
            lines.append("> *No audible speech or dialogue detected in the media sample.*")
        lines.append("")

        # 2. News Verification
        lines.append(f"### 2. News Verification ({verdict_icon} {verdict})")
        lines.append(f"- **Main Claim**: *\"{news.get('main_claim', 'N/A')}\"*")
        lines.append(f"- **Verdict**: **{verdict}**")
        lines.append(f"- **Explanation**: {news.get('explanation', 'N/A')}")

        supp = news.get("supporting_evidence", [])
        if supp:
            lines.append("- **Supporting Evidence**:")
            for item in supp:
                lines.append(f"  - {item}")
        else:
            lines.append("- **Supporting Evidence**: *None found in verified news channels or official gazettes.*")

        contra = news.get("contradicting_evidence", [])
        if contra:
            lines.append("- **Contradicting Evidence**:")
            for item in contra:
                lines.append(f"  - {item}")
        else:
            lines.append("- **Contradicting Evidence**: *No direct official refutation found.*")

        sources = news.get("source_links", [])
        if sources:
            lines.append("- **Reliable Source Links**:")
            for s in sources:
                lines.append(f"  - [{s.get('title', 'Verified Source')}]({s.get('url', '#')})")
        else:
            lines.append("- **Reliable Source Links**: *No authoritative public sources indexed yet for this specific claim.*")
        lines.append("")

        # 3. AI Media Detection
        lines.append(f"### 3. AI Media Detection ({ai_icon} {ai_res})")
        lines.append(f"- **Result**: **{ai_res}**" + (f" *(Confidence: {ai.get('confidence_score')}%*)" if ai.get('confidence_score') else ""))
        lines.append(f"- **Visual Analysis**: {ai.get('visual_analysis', 'N/A')}")
        lines.append(f"- **Audio Analysis**: {ai.get('audio_analysis', 'N/A')}")
        lines.append(f"- **Technical Limitations**: {ai.get('technical_limitations', 'N/A')}")
        lines.append("")

        # 4. Overall Assessment
        lines.append("### 4. Overall Assessment")
        lines.append(f"- **Summary of Findings**: {overall.get('summary', 'Review the verified evidence and media analysis before circulating.')}")
        lines.append(f"- **Evidence Strength**: **{overall.get('evidence_strength', 'Moderate')}**")
        lines.append("- **What you should verify before sharing**:")
        checklist = overall.get("sharing_checklist", [
            "Check official government and institutional portals for formal notifications.",
            "Compare with leading national news outlets before assuming authenticity.",
            "Be cautious of unverified claims with sensationalist musical scores or urgent captions."
        ])
        for check in checklist:
            lines.append(f"  - [ ] {check}")

        lines.append("")
        lines.append("> ⚠️ **Safety & Impartiality Notice**: NOVA AI provides evidentiary analysis based on publicly accessible data and AI forensics. Detection indicators do not constitute legal proof. Always exercise critical judgment when reviewing viral social media content.")

        return "\n".join(lines)
