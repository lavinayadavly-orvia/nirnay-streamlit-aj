from __future__ import annotations

import csv
import io
import json
from copy import deepcopy
from datetime import datetime

import pandas as pd
import streamlit as st

from demo_data import (
    APP_DISCLAIMER,
    APP_SUBTITLE,
    APP_TITLE,
    DEMO_MODE_LABEL,
    LEADERSHIP_METRICS,
    SCREENS,
    get_case_library,
)


def configure_page() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="🛡️", layout="wide")


def apply_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background: linear-gradient(180deg, #eef8fc 0%, #f7fbfd 100%);
            color: #1e2a36;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #071e3d 0%, #0b3f75 100%);
        }
        [data-testid="stSidebar"] .stMarkdown,
        [data-testid="stSidebar"] .stMarkdown *,
        [data-testid="stSidebar"] .stCaption,
        [data-testid="stSidebar"] .stCaption *,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #f5fbff !important;
        }
        .nirnay-banner {
            background: linear-gradient(135deg, #071e3d 0%, #0b3f75 72%, #125392 100%);
            border: 1px solid rgba(24, 166, 184, 0.2);
            border-radius: 18px;
            padding: 1.25rem 1.35rem;
            color: white;
            margin-bottom: 1rem;
            box-shadow: 0 16px 32px rgba(7, 30, 61, 0.12);
        }
        .nirnay-banner h1, .nirnay-banner p {
            color: white;
            margin: 0;
        }
        .card {
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid rgba(11, 63, 117, 0.12);
            border-radius: 16px;
            padding: 1rem 1.1rem;
            box-shadow: 0 10px 24px rgba(11, 63, 117, 0.05);
            margin-bottom: 1rem;
        }
        .small-note {
            color: #5c6b7a;
            font-size: 0.92rem;
        }
        .entity-box {
            background: white;
            border: 1px solid rgba(11, 63, 117, 0.12);
            border-radius: 16px;
            padding: 1rem;
            min-height: 260px;
            line-height: 1.7;
            white-space: pre-wrap;
        }
        .case-chip {
            display: inline-block;
            background: rgba(24, 166, 184, 0.12);
            color: #0b3f75;
            border: 1px solid rgba(24, 166, 184, 0.24);
            border-radius: 999px;
            padding: 0.2rem 0.55rem;
            font-size: 0.78rem;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_state() -> None:
    if "demo_cases" not in st.session_state:
        st.session_state.demo_cases = get_case_library()
    if "active_case_key" not in st.session_state:
        st.session_state.active_case_key = next(iter(st.session_state.demo_cases))
    if "active_case" not in st.session_state:
        st.session_state.active_case = deepcopy(st.session_state.demo_cases[st.session_state.active_case_key])
    if "screen" not in st.session_state:
        st.session_state.screen = SCREENS[0]
    if "compare_filter" not in st.session_state:
        st.session_state.compare_filter = "All changes"


def get_active_case() -> dict:
    return st.session_state.active_case


def save_active_case(case: dict) -> None:
    st.session_state.active_case = case


def set_active_case(case_key: str) -> None:
    st.session_state.active_case_key = case_key
    st.session_state.active_case = deepcopy(st.session_state.demo_cases[case_key])


def set_screen(screen: str) -> None:
    st.session_state.screen = screen


def timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def add_audit_event(module: str, action: str, confidence: float, reviewer_action: str, final_status: str, source_reference: str, note: str) -> None:
    case = get_active_case()
    case["audit_events"].append(
        {
            "timestamp": timestamp(),
            "module": module,
            "action": action,
            "confidence": round(confidence, 2),
            "reviewer_action": reviewer_action,
            "final_status": final_status,
            "source_reference": source_reference,
            "note": note,
        }
    )
    save_active_case(case)


def confirm_reviewer_action(module: str, decision: str, note: str, source_reference: str, confidence: float = 1.0, final_status: str = "Confirmed") -> None:
    case = get_active_case()
    case["reviewer_decisions"].append(
        {
            "timestamp": timestamp(),
            "module": module,
            "decision": decision,
            "note": note,
        }
    )
    save_active_case(case)
    add_audit_event(
        module=module,
        action="Reviewer confirmation recorded",
        confidence=confidence,
        reviewer_action=decision,
        final_status=final_status,
        source_reference=source_reference,
        note=note,
    )


def render_banner(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="nirnay-banner">
            <p style="font-size:0.8rem; text-transform:uppercase; letter-spacing:0.04em; opacity:0.82;">{DEMO_MODE_LABEL}</p>
            <h1 style="font-size:2rem; margin-top:0.25rem;">{title}</h1>
            <p style="margin-top:0.55rem; max-width:64rem; opacity:0.95;">{subtitle}</p>
            <p style="margin-top:0.8rem; font-size:0.92rem; opacity:0.88;">{APP_DISCLAIMER}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> str:
    case = get_active_case()
    with st.sidebar:
        st.markdown(f"## {APP_TITLE}")
        st.caption(DEMO_MODE_LABEL)
        st.caption(APP_SUBTITLE)
        case_key = st.selectbox(
            "Active case packet",
            options=list(st.session_state.demo_cases.keys()),
            index=list(st.session_state.demo_cases.keys()).index(st.session_state.active_case_key),
            format_func=lambda key: st.session_state.demo_cases[key]["title"],
        )
        if case_key != st.session_state.active_case_key:
            set_active_case(case_key)
            case = get_active_case()
        screen = st.radio("Review workflow", options=SCREENS, index=SCREENS.index(st.session_state.screen))
        st.session_state.screen = screen

        with st.expander("Current case packet", expanded=True):
            st.write(f"**Case ID:** {case['case_id']}")
            st.write(f"**Packet ID:** {case['packet_id']}")
            st.write(f"**Reviewer:** {case['reviewer']}")
            st.write(f"**Status:** {case['status']}")
            st.write(f"**Current stage:** {case['current_stage']}")
            st.write(f"**Selected document:** {case['documents'][case['selected_document_id']]['name']}")

        st.info(APP_DISCLAIMER)
    return screen


def render_metrics() -> None:
    columns = st.columns(3)
    for index, metric in enumerate(LEADERSHIP_METRICS):
        with columns[index % 3]:
            st.metric(metric["label"], metric["value"], help=metric["detail"])


def render_case_header(case: dict) -> None:
    st.markdown(
        f"""
        <div class="card">
            <span class="case-chip">{case['packet_id']}</span>
            <h3 style="margin-top:0.75rem;">{case['title']}</h3>
            <p class="small-note">Reviewer: {case['reviewer']} | Status: {case['status']} | Current stage: {case['current_stage']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def run_classification() -> None:
    case = get_active_case()
    document = case["documents"][case["selected_document_id"]]
    if "classification" not in document:
        st.warning("This document does not have seeded intake classification output.")
        return
    case["document_classification"] = deepcopy(document["classification"])
    case["structured_synopsis"] = deepcopy(document["synopsis"])
    case["export_readiness"]["classification"] = True
    case["current_stage"] = "Document Intake"
    save_active_case(case)
    add_audit_event(
        "Document Intake",
        "Classification completed",
        document["confidence"],
        "AI output generated",
        "Generated",
        document["name"],
        "Probable document type and structured synopsis recorded on the active case packet.",
    )


def apply_redaction_filters(case: dict) -> str:
    source_text = case["documents"][case["protected_view"]["source_document_id"]]["raw_text"]
    redacted = source_text
    for entity in case["protected_view"]["entities"]:
        show_category = case["protected_view"]["category_filters"].get(entity["category"], True)
        if entity["approved"] and show_category:
            redacted = redacted.replace(entity["value"], entity["replacement"])
    return redacted


def validate_redaction() -> None:
    case = get_active_case()
    low_confidence = [
        entity["label"] for entity in case["protected_view"]["entities"] if entity["confidence"] < 0.9
    ]
    summary = (
        f"{sum(1 for entity in case['protected_view']['entities'] if entity['approved'])} identifiers approved for protected review. "
        f"{len(low_confidence)} low-confidence entities remain subject to reviewer confirmation."
    )
    case["protected_view"]["validated"] = True
    case["protected_view"]["validation_summary"] = summary
    case["protected_view"]["escalation_status"] = (
        "Escalation required" if low_confidence else "No escalation required"
    )
    case["export_readiness"]["protected_view"] = True
    case["current_stage"] = "Protected View"
    save_active_case(case)
    add_audit_event(
        "Protected View",
        "Protected view validated",
        0.93,
        "Reviewer confirmation pending",
        "Validated",
        case["documents"][case["protected_view"]["source_document_id"]]["name"],
        summary,
    )


def create_sae_packet() -> str:
    case = get_active_case()
    sae = case["sae_review"]
    missing = ", ".join(item["item"] for item in sae["missing_info"] if not item["resolved"]) or "None"
    packet = (
        f"Nirnay SAE Review Packet\n"
        f"Case ID: {case['case_id']}\n"
        f"Source: {case['documents']['sae']['name']}\n"
        f"Patient profile: {sae['patient_profile']}\n"
        f"Event: {sae['event']}\n"
        f"Seriousness: {sae['seriousness']}\n"
        f"Reviewer severity: {sae['severity']}\n"
        f"Causality: {sae['causality']}\n"
        f"Action taken: {sae['action_taken']}\n"
        f"Outcome: {sae['outcome']}\n"
        f"Missing information: {missing}\n"
        f"Reviewer notes: {sae['reviewer_notes']}\n"
        f"{APP_DISCLAIMER}"
    )
    case["sae_review"]["review_packet"] = packet
    case["export_readiness"]["sae_packet"] = True
    case["current_stage"] = "SAE Review"
    save_active_case(case)
    add_audit_event(
        "SAE Review",
        "SAE review packet created",
        0.94,
        "Packet ready",
        "Generated",
        case["documents"]["sae"]["name"],
        "Structured safety review packet generated from deterministic seeded outputs.",
    )
    return packet


def create_compare_packet() -> str:
    case = get_active_case()
    amendment = case["documents"]["amendment"]
    lines = [
        "Nirnay Version Review Packet",
        f"Case ID: {case['case_id']}",
        f"Source: {amendment['name']}",
        "",
    ]
    for change in amendment["changes"]:
        lines.extend(
            [
                f"- {change['area']} | {change['classification']} | {change['impact_level']}",
                f"  Before: {change['before']}",
                f"  After: {change['after']}",
                f"  Regulatory impact: {change['impact']}",
            ]
        )
    lines.append("")
    lines.append(APP_DISCLAIMER)
    packet = "\n".join(lines)
    case["compare_review"]["review_packet"] = packet
    case["export_readiness"]["compare_packet"] = True
    case["current_stage"] = "Version Compare"
    save_active_case(case)
    add_audit_event(
        "Version Compare",
        "Comparison review packet created",
        amendment["confidence"],
        "Packet ready",
        "Generated",
        amendment["name"],
        "Substantive and administrative changes summarised for reviewer use.",
    )
    return packet


def generate_audit_packet() -> dict:
    case = get_active_case()
    packet = {
        "case_id": case["case_id"],
        "packet_id": case["packet_id"],
        "reviewer": case["reviewer"],
        "status": case["status"],
        "document_classification": case["document_classification"],
        "structured_synopsis": case["structured_synopsis"],
        "protected_view": {
            "validated": case["protected_view"]["validated"],
            "escalation_status": case["protected_view"]["escalation_status"],
            "validation_summary": case["protected_view"]["validation_summary"],
        },
        "sae_review_packet_ready": bool(case["sae_review"]["review_packet"]),
        "compare_review_packet_ready": bool(case["compare_review"]["review_packet"]),
        "reviewer_decisions": case["reviewer_decisions"],
        "audit_events": case["audit_events"],
    }
    case["export_readiness"]["audit_packet"] = True
    case["current_stage"] = "Audit Trail"
    save_active_case(case)
    add_audit_event(
        "Audit Trail",
        "Audit packet generated",
        1.0,
        "Audit packet ready",
        "Generated",
        case["packet_id"],
        "Consolidated audit packet prepared from the active case state.",
    )
    return packet


def to_json_bytes(payload: object) -> bytes:
    return json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")


def to_csv_bytes(rows: list[dict]) -> bytes:
    if not rows:
        return b""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def audit_dataframe(case: dict) -> pd.DataFrame:
    return pd.DataFrame(case["audit_events"])
