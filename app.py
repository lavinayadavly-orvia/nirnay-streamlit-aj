from __future__ import annotations

import streamlit as st

from components import (
    APP_DISCLAIMER,
    SCREENS,
    add_audit_event,
    apply_redaction_filters,
    apply_styles,
    audit_dataframe,
    confirm_reviewer_action,
    configure_page,
    create_compare_packet,
    create_sae_packet,
    generate_audit_packet,
    get_active_case,
    init_state,
    render_banner,
    render_case_header,
    render_metrics,
    render_sidebar,
    run_classification,
    save_active_case,
    set_screen,
    to_csv_bytes,
    to_json_bytes,
    validate_redaction,
)


configure_page()
init_state()
apply_styles()
screen = render_sidebar()
case = get_active_case()


def go_to(screen_name: str) -> None:
    set_screen(screen_name)
    st.rerun()


def command_dashboard() -> None:
    case["current_stage"] = "Command Dashboard"
    save_active_case(case)
    render_banner(
        "Command Dashboard",
        "Opening screen and leadership command center for CDSCO-style assisted review. "
        "Use the active case packet to move from intake to protected review, safety review, comparison, and audit output.",
    )
    render_metrics()
    render_case_header(case)

    summary_cols = st.columns(3)
    with summary_cols[0]:
        st.metric("Selected document", case["documents"][case["selected_document_id"]]["type"])
        st.metric("Reviewer confirmations", len(case["reviewer_decisions"]))
    with summary_cols[1]:
        st.metric("Protected-view status", "Validated" if case["protected_view"]["validated"] else "Pending")
        st.metric("SAE packet", "Ready" if case["sae_review"]["review_packet"] else "Pending")
    with summary_cols[2]:
        st.metric("Compare packet", "Ready" if case["compare_review"]["review_packet"] else "Pending")
        st.metric("Audit packet", "Ready" if case["export_readiness"]["audit_packet"] else "Pending")

    st.markdown("### Leadership demo path")
    st.caption("Dashboard → Document Intake → Protected View → SAE Review → Version Compare → Audit Trail")
    action_cols = st.columns(3)
    with action_cols[0]:
        if st.button("Open live case in Document Intake", use_container_width=True):
            add_audit_event(
                "Command Dashboard",
                "Workflow routed",
                1.0,
                "Opened Document Intake",
                "Completed",
                case["packet_id"],
                "Leadership handoff initiated to Document Intake.",
            )
            go_to("Document Intake")
    with action_cols[1]:
        if st.button("Jump to SAE Review", use_container_width=True):
            add_audit_event(
                "Command Dashboard",
                "Workflow routed",
                1.0,
                "Opened SAE Review",
                "Completed",
                case["packet_id"],
                "Leadership handoff initiated to SAE Review.",
            )
            go_to("SAE Review")
    with action_cols[2]:
        if st.button("Open Audit Trail", use_container_width=True):
            go_to("Audit Trail")

    st.markdown("### Source packet overview")
    doc_cols = st.columns(3)
    for index, document in enumerate(case["documents"].values()):
        with doc_cols[index % 3]:
            with st.container(border=True):
                st.write(f"**{document['name']}**")
                st.write(f"Type: {document['type']}")
                st.write(f"Source: {document['source']}")
                st.write(f"Risk level: {document['risk_level']}")
                st.caption(document["preview"])


def document_intake() -> None:
    case["current_stage"] = "Document Intake"
    save_active_case(case)
    render_banner(
        "Document Intake",
        "Classify the selected submission, confirm the structured synopsis, and route the case into protected review.",
    )
    document_ids = list(case["documents"].keys())
    selected = st.selectbox(
        "Case packet document",
        options=document_ids,
        index=document_ids.index(case["selected_document_id"]),
        format_func=lambda doc_id: case["documents"][doc_id]["name"],
    )
    if selected != case["selected_document_id"]:
        case["selected_document_id"] = selected
        save_active_case(case)

    selected_document = case["documents"][case["selected_document_id"]]
    st.markdown("### Intake controls")
    control_cols = st.columns(4)
    with control_cols[0]:
        if st.button("Run classification", use_container_width=True):
            run_classification()
            st.success("Classification and structured synopsis recorded on the active case packet.")
    with control_cols[1]:
        if st.button("Confirm reviewer action", use_container_width=True):
            confirm_reviewer_action(
                "Document Intake",
                "Reviewer confirmed intake assessment",
                "Classification and synopsis accepted for downstream review.",
                selected_document["name"],
                confidence=selected_document["confidence"],
            )
            st.success("Reviewer confirmation recorded.")
    with control_cols[2]:
        if st.button("Escalate low-confidence intake", use_container_width=True):
            confirm_reviewer_action(
                "Document Intake",
                "Escalated",
                selected_document.get("classification", {}).get(
                    "escalation_recommendation",
                    "Escalation requested due to insufficient source certainty.",
                ),
                selected_document["name"],
                confidence=selected_document["confidence"],
                final_status="Escalated",
            )
            st.warning("Escalation recorded in the audit trail.")
    with control_cols[3]:
        if st.button("Move to Protected View", use_container_width=True):
            go_to("Protected View")

    detail_tab, synopsis_tab, source_tab = st.tabs(["Classification", "Synopsis", "Source"])
    with detail_tab:
        classification = case["document_classification"] or selected_document.get("classification", {})
        with st.container(border=True):
            st.write(f"**Probable type:** {classification.get('probable_type', 'Pending classification')}")
            st.write(f"**Severity / risk:** {classification.get('severity', selected_document['risk_level'])}")
            st.write(f"**Duplicate warning:** {classification.get('duplicate_warning', 'Pending classification')}")
            st.write(
                f"**Escalation recommendation:** {classification.get('escalation_recommendation', 'Pending classification')}"
            )
            st.write(f"**Source confidence:** {int(selected_document['confidence'] * 100)}%")
    with synopsis_tab:
        synopsis = case["structured_synopsis"] or selected_document.get("synopsis", {})
        with st.container(border=True):
            st.write(f"**Headline:** {synopsis.get('headline', 'Structured synopsis pending.')}")
            st.write(synopsis.get("summary", "Run classification to generate the deterministic synopsis."))
            for signal in synopsis.get("key_signals", []):
                st.write(f"- {signal}")
            if synopsis.get("reviewer_prompt"):
                st.info(synopsis["reviewer_prompt"])
    with source_tab:
        with st.container(border=True):
            st.write(selected_document["raw_text"])


def protected_view() -> None:
    case["current_stage"] = "Protected View"
    save_active_case(case)
    render_banner(
        "Protected View",
        "Review masked identifiers before assisted downstream use. Low-confidence outputs must be explicitly confirmed or escalated.",
    )
    protected = case["protected_view"]
    source_document = case["documents"][protected["source_document_id"]]

    filter_cols = st.columns(4)
    with filter_cols[0]:
        pii = st.checkbox("Mask PII", value=protected["category_filters"]["PII"])
    with filter_cols[1]:
        phi = st.checkbox("Mask PHI", value=protected["category_filters"]["PHI"])
    with filter_cols[2]:
        st.metric("Detected entities", len(protected["entities"]))
    with filter_cols[3]:
        st.metric("Low-confidence entities", sum(1 for entity in protected["entities"] if entity["confidence"] < 0.9))

    if pii != protected["category_filters"]["PII"] or phi != protected["category_filters"]["PHI"]:
        protected["category_filters"]["PII"] = pii
        protected["category_filters"]["PHI"] = phi
        save_active_case(case)

    action_cols = st.columns(4)
    with action_cols[0]:
        if st.button("Validate redaction", use_container_width=True):
            validate_redaction()
            st.success(get_active_case()["protected_view"]["validation_summary"])
    with action_cols[1]:
        if st.button("Confirm reviewer action", use_container_width=True):
            confirm_reviewer_action(
                "Protected View",
                "Reviewer confirmed protected view",
                "Protected view accepted for reviewer-controlled use.",
                source_document["name"],
                confidence=0.95,
            )
            st.success("Reviewer confirmation recorded.")
    with action_cols[2]:
        if st.button("Escalate low-confidence", use_container_width=True):
            confirm_reviewer_action(
                "Protected View",
                "Escalated",
                "Low-confidence identifiers require reviewer-led escalation before external sharing.",
                source_document["name"],
                confidence=0.89,
                final_status="Escalated",
            )
            st.warning("Escalation recorded.")
    with action_cols[3]:
        if st.button("Open SAE Review", use_container_width=True):
            go_to("SAE Review")

    text_cols = st.columns(2)
    with text_cols[0]:
        st.markdown("#### Original text")
        st.markdown(f"<div class='entity-box'>{source_document['raw_text']}</div>", unsafe_allow_html=True)
    with text_cols[1]:
        st.markdown("#### Protected view")
        st.markdown(f"<div class='entity-box'>{apply_redaction_filters(case)}</div>", unsafe_allow_html=True)

    st.markdown("### Entity review register")
    for index, entity in enumerate(protected["entities"]):
        cols = st.columns([1.5, 1, 0.8, 0.9])
        with cols[0]:
            st.write(f"**{entity['label'].title()}**")
            st.caption(entity["value"])
        with cols[1]:
            st.write(entity["category"])
            st.caption(entity["replacement"])
        with cols[2]:
            st.write(f"{int(entity['confidence'] * 100)}%")
        with cols[3]:
            approved = st.checkbox("Approve", value=entity["approved"], key=f"entity_{index}")
            if approved != entity["approved"]:
                entity["approved"] = approved
                save_active_case(case)

    if protected["validation_summary"]:
        st.info(protected["validation_summary"])
    st.download_button(
        "Download protected view JSON",
        data=to_json_bytes(
            {
                "case_id": case["case_id"],
                "source_document": source_document["name"],
                "validated": protected["validated"],
                "escalation_status": protected["escalation_status"],
                "redacted_text": apply_redaction_filters(case),
                "entities": protected["entities"],
            }
        ),
        file_name=f"{case['case_id']}_protected_view.json",
        mime="application/json",
        use_container_width=True,
    )


def sae_review() -> None:
    case["current_stage"] = "SAE Review"
    save_active_case(case)
    render_banner(
        "SAE Review",
        "Review seriousness and severity extraction with source-linked evidence and explicit reviewer confirmation.",
    )
    sae = case["sae_review"]

    metrics = st.columns(4)
    metrics[0].metric("Seriousness", sae["seriousness"])
    metrics[1].metric("Severity", sae["severity"])
    metrics[2].metric("Missing information", sum(1 for item in sae["missing_info"] if not item["resolved"]))
    metrics[3].metric("Review packet", "Ready" if sae["review_packet"] else "Pending")

    summary_tab, evidence_tab, reviewer_tab = st.tabs(["Summary", "Evidence", "Reviewer"])
    with summary_tab:
        with st.container(border=True):
            st.write(f"**Patient profile:** {sae['patient_profile']}")
            st.write(f"**Event:** {sae['event']}")
            st.write(f"**Causality:** {sae['causality']}")
            st.write(f"**Action taken:** {sae['action_taken']}")
            st.write(f"**Outcome:** {sae['outcome']}")
    with evidence_tab:
        for key, value in sae["evidence"].items():
            with st.expander(key.replace("_", " ").title()):
                st.write(value)
    with reviewer_tab:
        severity = st.selectbox(
            "Reviewer severity classification",
            options=[
                "Death",
                "Life-threatening",
                "Hospitalisation",
                "Disability",
                "Medically significant",
                "Non-serious",
            ],
            index=[
                "Death",
                "Life-threatening",
                "Hospitalisation",
                "Disability",
                "Medically significant",
                "Non-serious",
            ].index(sae["severity"]),
        )
        if severity != sae["severity"]:
            sae["severity"] = severity
            save_active_case(case)
        reviewer_notes = st.text_area("Reviewer notes", value=sae["reviewer_notes"], height=130)
        if reviewer_notes != sae["reviewer_notes"]:
            sae["reviewer_notes"] = reviewer_notes
            save_active_case(case)
        for item in sae["missing_info"]:
            resolved = st.checkbox(item["item"], value=item["resolved"], key=f"missing_{item['item']}")
            if resolved != item["resolved"]:
                item["resolved"] = resolved
                save_active_case(case)

    action_cols = st.columns(4)
    with action_cols[0]:
        if st.button("Confirm reviewer action", use_container_width=True):
            confirm_reviewer_action(
                "SAE Review",
                "Reviewer confirmed SAE assessment",
                f"Severity confirmed as {sae['severity']}.",
                case["documents"]["sae"]["name"],
                confidence=0.94,
            )
            st.success("Reviewer confirmation recorded.")
    with action_cols[1]:
        if st.button("Escalate low-confidence", use_container_width=True):
            confirm_reviewer_action(
                "SAE Review",
                "Escalated",
                "SAE output escalated due to unresolved source gaps or safety significance.",
                case["documents"]["sae"]["name"],
                confidence=0.9,
                final_status="Escalated",
            )
            st.warning("Escalation recorded.")
    with action_cols[2]:
        if st.button("Create review packet", use_container_width=True):
            packet = create_sae_packet()
            st.success("SAE review packet created.")
            st.text_area("Generated review packet", value=packet, height=220)
    with action_cols[3]:
        if st.button("Open Version Compare", use_container_width=True):
            go_to("Version Compare")

    if sae["review_packet"]:
        st.download_button(
            "Download SAE review packet",
            data=sae["review_packet"].encode("utf-8"),
            file_name=f"{case['case_id']}_sae_review_packet.txt",
            mime="text/plain",
            use_container_width=True,
        )


def version_compare() -> None:
    case["current_stage"] = "Version Compare"
    save_active_case(case)
    render_banner(
        "Version Compare",
        "Show substantive and administrative changes with explicit regulatory impact and reviewer-controlled packet generation.",
    )
    amendment = case["documents"]["amendment"]
    compare = case["compare_review"]

    filter_choice = st.radio(
        "Change filter",
        options=["All changes", "Eligibility", "Endpoint", "Consent language"],
        index=["All changes", "Eligibility", "Endpoint", "Consent language"].index(st.session_state.compare_filter),
        horizontal=True,
    )
    st.session_state.compare_filter = filter_choice
    compare["selected_filter"] = filter_choice
    save_active_case(case)

    text_cols = st.columns(2)
    with text_cols[0]:
        st.text_area("Baseline version", value=amendment["base_text"], height=180, disabled=True)
    with text_cols[1]:
        st.text_area("Updated version", value=amendment["updated_text"], height=180, disabled=True)

    st.markdown("### Change analysis")
    visible_changes = [
        change for change in amendment["changes"] if filter_choice == "All changes" or change["area"] == filter_choice
    ]
    for change in visible_changes:
        with st.expander(f"{change['area']} | {change['classification']} | {change['impact_level']} impact", expanded=False):
            st.write(f"**Before:** {change['before']}")
            st.write(f"**After:** {change['after']}")
            st.write(f"**Regulatory impact:** {change['impact']}")

    action_cols = st.columns(4)
    with action_cols[0]:
        if st.button("Confirm reviewer action", use_container_width=True):
            confirm_reviewer_action(
                "Version Compare",
                "Reviewer confirmed comparison output",
                "Material changes reviewed and accepted for packet generation.",
                amendment["name"],
                confidence=amendment["confidence"],
            )
            st.success("Reviewer confirmation recorded.")
    with action_cols[1]:
        if st.button("Escalate low-confidence", use_container_width=True):
            confirm_reviewer_action(
                "Version Compare",
                "Escalated",
                "Substantive protocol change escalated for supervisory review.",
                amendment["name"],
                confidence=0.91,
                final_status="Escalated",
            )
            st.warning("Escalation recorded.")
    with action_cols[2]:
        if st.button("Create review packet", use_container_width=True):
            packet = create_compare_packet()
            st.success("Version comparison review packet created.")
            st.text_area("Generated comparison packet", value=packet, height=240)
    with action_cols[3]:
        if st.button("Open Audit Trail", use_container_width=True):
            go_to("Audit Trail")

    if compare["review_packet"]:
        st.download_button(
            "Download comparison packet",
            data=compare["review_packet"].encode("utf-8"),
            file_name=f"{case['case_id']}_version_compare_packet.txt",
            mime="text/plain",
            use_container_width=True,
        )


def audit_trail() -> None:
    case["current_stage"] = "Audit Trail"
    save_active_case(case)
    render_banner(
        "Audit Trail",
        "Review the authoritative record of generated outputs, reviewer actions, confidence levels, and export readiness.",
    )
    df = audit_dataframe(case)
    search = st.text_input("Search audit events", value="")
    if search:
        lowered = search.lower()
        df = df[df.astype(str).apply(lambda column: column.str.lower().str.contains(lowered, na=False)).any(axis=1)]

    st.dataframe(df, use_container_width=True, hide_index=True)
    st.markdown("### Audit detail")
    for event in case["audit_events"][-5:][::-1]:
        with st.expander(f"{event['timestamp']} | {event['module']} | {event['reviewer_action']}", expanded=False):
            st.write(f"**Action:** {event['action']}")
            st.write(f"**Confidence:** {event['confidence']}")
            st.write(f"**Final status:** {event['final_status']}")
            st.write(f"**Source reference:** {event['source_reference']}")
            st.write(f"**Detail:** {event['note']}")

    st.markdown("### Regulatory review packet summary")
    with st.container(border=True):
        st.write(f"**Ingested submission:** {case['documents']['submission']['name']}")
        st.write(f"**Protected view status:** {case['protected_view']['escalation_status']}")
        st.write(f"**SAE packet ready:** {'Yes' if case['sae_review']['review_packet'] else 'No'}")
        st.write(f"**Compare packet ready:** {'Yes' if case['compare_review']['review_packet'] else 'No'}")
        st.write(f"**Reviewer confirmations:** {len(case['reviewer_decisions'])}")
        st.write("**Pending items:**")
        pending = [
            item["item"]
            for item in case["sae_review"]["missing_info"]
            if not item["resolved"]
        ]
        if pending:
            for item in pending:
                st.write(f"- {item}")
        else:
            st.write("- No open safety information gaps in the active packet.")

    action_cols = st.columns(3)
    with action_cols[0]:
        if st.button("Confirm reviewer action", use_container_width=True):
            confirm_reviewer_action(
                "Audit Trail",
                "Reviewer confirmed audit record",
                "Audit record reviewed and accepted for supervisory use.",
                case["packet_id"],
            )
            st.success("Reviewer confirmation recorded.")
    with action_cols[1]:
        if st.button("Generate audit packet", use_container_width=True):
            packet = generate_audit_packet()
            st.success("Audit packet generated.")
            st.download_button(
                "Download audit packet JSON",
                data=to_json_bytes(packet),
                file_name=f"{case['case_id']}_audit_packet.json",
                mime="application/json",
                use_container_width=True,
            )
    with action_cols[2]:
        st.download_button(
            "Download audit log CSV",
            data=to_csv_bytes(case["audit_events"]),
            file_name=f"{case['case_id']}_audit_log.csv",
            mime="text/csv",
            use_container_width=True,
        )

    st.info(APP_DISCLAIMER)


ROUTES = {
    "Command Dashboard": command_dashboard,
    "Document Intake": document_intake,
    "Protected View": protected_view,
    "SAE Review": sae_review,
    "Version Compare": version_compare,
    "Audit Trail": audit_trail,
}


ROUTES[screen]()
