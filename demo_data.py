from __future__ import annotations

from copy import deepcopy

APP_TITLE = "Nirnay"
APP_SUBTITLE = (
    "AI-assisted regulatory review workbench for structured evidence, protected data, "
    "and audit-ready decisions."
)
APP_DISCLAIMER = (
    "AI-assisted decision support. Final regulatory judgement remains with authorised CDSCO reviewer."
)
DEMO_MODE_LABEL = "Simulated secure regulatory environment"

SCREENS = [
    "Command Dashboard",
    "Document Intake",
    "Protected View",
    "SAE Review",
    "Version Compare",
    "Audit Trail",
]

LEADERSHIP_METRICS = [
    {"label": "Average review time reduced", "value": "31%", "detail": "Preparation time reduction in seeded workflows."},
    {"label": "Cases triaged today", "value": "24", "detail": "Safety and submission packets moved through assisted review."},
    {"label": "Critical safety flags", "value": "7", "detail": "Serious events and material protocol changes needing attention."},
    {"label": "Low-confidence escalations", "value": "3", "detail": "Outputs held for reviewer confirmation instead of silent acceptance."},
    {"label": "Audit packets generated", "value": "12", "detail": "Source-linked outputs prepared for supervisory review."},
    {"label": "Protected-data compliance", "value": "99%", "detail": "Protected view prepared before assisted downstream analysis."},
]


def _event(module: str, action: str, confidence: float, reviewer_action: str, final_status: str, source_reference: str, note: str) -> dict:
    return {
        "timestamp": "2026-04-15 10:15:00",
        "module": module,
        "action": action,
        "confidence": confidence,
        "reviewer_action": reviewer_action,
        "final_status": final_status,
        "source_reference": source_reference,
        "note": note,
    }


CASE_LIBRARY = {
    "case-hbt17": {
        "case_id": "CASE-HBT17-204",
        "packet_id": "NIRNAY-PKT-2026-0415-01",
        "title": "HBT-17 submission and safety review packet",
        "reviewer": "Dr. Kavita Menon",
        "status": "In assisted review",
        "selected_document_id": "submission",
        "current_stage": "Command Dashboard",
        "documents": {
            "submission": {
                "id": "submission",
                "name": "CT-23_SUGAM_submission_v1.pdf",
                "type": "SUGAM Submission",
                "source": "SUGAM intake mirror",
                "confidence": 0.96,
                "risk_level": "High",
                "preview": "Phase II autoimmune dermatitis submission with missing ethics reference and indemnity indexing gap.",
                "raw_text": (
                    "Application CT-23-2026-1148 submitted by Helix Biotech Pvt Ltd for Phase II "
                    "evaluation of HBT-17 in autoimmune dermatitis. Ethics committee approval reference "
                    "and indemnity attachment remain pending in the current packet."
                ),
                "classification": {
                    "probable_type": "SUGAM Submission",
                    "severity": "High",
                    "duplicate_warning": "Cross-check against prior amendment bundle recommended.",
                    "escalation_recommendation": "Proceed to reviewer-led completeness review before progression.",
                },
                "synopsis": {
                    "headline": "Submission packet requires completeness-led review before decision readiness.",
                    "summary": (
                        "The submission requests Phase II review for HBT-17. Missing administrative references "
                        "and attachment validation remain open."
                    ),
                    "key_signals": [
                        "Phase II autoimmune dermatitis study packet.",
                        "Ethics committee approval reference not visible in the current bundle.",
                        "Indemnity attachment requires reviewer confirmation in the source system.",
                    ],
                    "reviewer_prompt": "Confirm ethics reference and indemnity attachment before closing intake review.",
                },
            },
            "sae": {
                "id": "sae",
                "name": "SAE_narrative_subject_204.txt",
                "type": "SAE Narrative",
                "source": "Safety intake batch",
                "confidence": 0.94,
                "risk_level": "Critical",
                "preview": "Hospitalisation after dosing with incomplete concomitant medication history.",
                "raw_text": (
                    "Patient Name: Meera S. Nair\n"
                    "Age: 46 years\n"
                    "Initials: M.S.\n"
                    "Phone: 9876543210\n"
                    "Address: 14 Lake View Road, Bengaluru 560034\n"
                    "Hospital ID: HBT-AC-204\n"
                    "Investigator Name: Dr. Kavita Menon\n"
                    "Site Name: Apex Care Hospital, Bengaluru\n"
                    "Sponsor Name: Helix Biotech Pvt Ltd\n\n"
                    "Subject AC-204 developed diffuse rash, hypotension, and breathing difficulty "
                    "approximately 30 minutes after investigational product dosing. The subject was "
                    "admitted for monitoring, treated with intravenous fluids and antihistamines, and "
                    "remained hospitalised overnight. Concomitant medication history is not fully documented."
                ),
            },
            "amendment": {
                "id": "amendment",
                "name": "protocol_amendment_3_redline.pdf",
                "type": "Protocol Amendment",
                "source": "Protocol amendment intake",
                "confidence": 0.95,
                "risk_level": "High",
                "preview": "Eligibility, endpoint timing, and consent language have changed against the prior version.",
                "base_text": (
                    "Eligibility: Adults aged 18 to 65 years with documented autoimmune dermatitis.\n"
                    "Endpoint: Primary endpoint assessed at week 12.\n"
                    "Consent: Optional biomarker storage described as future unspecified research use."
                ),
                "updated_text": (
                    "Eligibility: Adults aged 18 to 70 years with documented autoimmune dermatitis "
                    "and controlled comorbid hypertension.\n"
                    "Endpoint: Primary endpoint assessed at week 16 with secondary flare reduction analysis.\n"
                    "Consent: Optional biomarker storage limited to protocol-defined immunology research "
                    "with explicit withdrawal language."
                ),
                "changes": [
                    {
                        "area": "Eligibility",
                        "classification": "Substantive",
                        "impact_level": "High",
                        "before": "Adults aged 18 to 65 years.",
                        "after": "Adults aged 18 to 70 years with controlled comorbid hypertension.",
                        "impact": "Expands eligibility and introduces comorbidity criteria requiring reviewer scrutiny.",
                    },
                    {
                        "area": "Endpoint",
                        "classification": "Substantive",
                        "impact_level": "High",
                        "before": "Primary endpoint assessed at week 12.",
                        "after": "Primary endpoint assessed at week 16 with secondary flare reduction analysis.",
                        "impact": "Changes endpoint timing and adds a new analysis that affects interpretability.",
                    },
                    {
                        "area": "Consent language",
                        "classification": "Substantive",
                        "impact_level": "Medium",
                        "before": "Future unspecified research use for stored biomarkers.",
                        "after": "Storage limited to protocol-defined immunology research with explicit withdrawal language.",
                        "impact": "Narrows future use and strengthens participant withdrawal language.",
                    },
                ],
            },
        },
        "document_classification": {},
        "structured_synopsis": {},
        "protected_view": {
            "source_document_id": "sae",
            "validated": False,
            "validation_summary": "",
            "escalation_status": "Pending reviewer confirmation",
            "category_filters": {"PII": True, "PHI": True},
            "entities": [
                {"label": "patient name", "category": "PII", "value": "Meera S. Nair", "replacement": "[PATIENT-NAME-001]", "confidence": 0.98, "approved": True},
                {"label": "age", "category": "PHI", "value": "46 years", "replacement": "[AGE-001]", "confidence": 0.96, "approved": True},
                {"label": "initials", "category": "PII", "value": "M.S.", "replacement": "[INITIALS-001]", "confidence": 0.93, "approved": True},
                {"label": "phone", "category": "PII", "value": "9876543210", "replacement": "[PHONE-001]", "confidence": 0.89, "approved": True},
                {"label": "address", "category": "PII", "value": "14 Lake View Road, Bengaluru 560034", "replacement": "[ADDRESS-001]", "confidence": 0.91, "approved": True},
                {"label": "hospital id", "category": "PHI", "value": "HBT-AC-204", "replacement": "[HOSPITAL-ID-001]", "confidence": 0.88, "approved": True},
                {"label": "investigator name", "category": "PII", "value": "Dr. Kavita Menon", "replacement": "[INVESTIGATOR-001]", "confidence": 0.95, "approved": True},
                {"label": "site name", "category": "PII", "value": "Apex Care Hospital, Bengaluru", "replacement": "[SITE-001]", "confidence": 0.94, "approved": True},
                {"label": "sponsor name", "category": "PII", "value": "Helix Biotech Pvt Ltd", "replacement": "[SPONSOR-001]", "confidence": 0.94, "approved": True},
            ],
        },
        "sae_review": {
            "patient_profile": "Female subject, 46 years, autoimmune dermatitis study participant.",
            "event": "Diffuse rash, hypotension, and breathing difficulty within 30 minutes of dosing.",
            "seriousness": "Hospitalisation",
            "severity": "Hospitalisation",
            "causality": "Possibly related",
            "action_taken": "Investigational product held; antihistamines and IV fluids administered.",
            "outcome": "Stabilised after overnight admission; follow-up narrative pending.",
            "missing_info": [
                {"item": "Concomitant medication history", "resolved": False},
                {"item": "Discharge summary attachment", "resolved": False},
            ],
            "evidence": {
                "patient_profile": "Age and subject context are explicitly stated in the narrative header.",
                "event": "Clinical symptoms and timing are described in the event paragraph.",
                "seriousness": "Narrative states overnight admission for monitoring.",
                "causality": "Investigator note supports a provisional relatedness view pending history.",
            },
            "reviewer_notes": "Hospitalisation basis appears supported. Medication history remains incomplete.",
            "review_packet": "",
        },
        "compare_review": {
            "selected_filter": "All changes",
            "review_packet": "",
        },
        "reviewer_decisions": [],
        "audit_events": [
            _event(
                "Command Dashboard",
                "Seeded case loaded",
                1.0,
                "Visible to reviewer",
                "Completed",
                "NIRNAY-PKT-2026-0415-01",
                "Escalated HBT-17 packet loaded into the demo workbench.",
            )
        ],
        "export_readiness": {
            "classification": False,
            "protected_view": False,
            "sae_packet": False,
            "compare_packet": False,
            "audit_packet": False,
        },
    },
    "case-md7": {
        "case_id": "CASE-MD7-332",
        "packet_id": "NIRNAY-PKT-2026-0415-02",
        "title": "HBT-MD7 reference review packet",
        "reviewer": "Rohan Iyer",
        "status": "Audit-ready reference packet",
        "selected_document_id": "submission",
        "current_stage": "Command Dashboard",
        "documents": {
            "submission": {
                "id": "submission",
                "name": "MDO_form12_submission_packet.docx",
                "type": "MD Online Submission",
                "source": "MD Online mirror",
                "confidence": 0.95,
                "risk_level": "Medium",
                "preview": "Device application packet with only minor administrative follow-up remaining.",
                "raw_text": (
                    "Application MDO-14-2026-332 requests import and clinical performance evaluation "
                    "for implantable glucose sensor HBT-MD7. Insurance attachment reference and "
                    "authorised signatory date require confirmation."
                ),
                "classification": {
                    "probable_type": "MD Online Submission",
                    "severity": "Medium",
                    "duplicate_warning": "Cross-check against MD Online reference bundle recommended.",
                    "escalation_recommendation": "Proceed after limited administrative validation.",
                },
                "synopsis": {
                    "headline": "Reference packet is close to audit-ready status.",
                    "summary": "The submission is largely complete, with only limited administrative follow-up remaining.",
                    "key_signals": [
                        "Device application packet for HBT-MD7.",
                        "Insurance reference needs confirmation.",
                        "Authorised signatory date should be verified in the source record.",
                    ],
                    "reviewer_prompt": "Validate insurance reference and signatory date before closure.",
                },
            },
            "sae": {
                "id": "sae",
                "name": "sae_follow_up_subject_117.pdf",
                "type": "SAE Narrative",
                "source": "Safety follow-up queue",
                "confidence": 0.93,
                "risk_level": "High",
                "preview": "Follow-up safety packet with hospitalisation and sponsor notification evidence.",
                "raw_text": (
                    "Patient Name: R. Kumar\n"
                    "Age: 58 years\n"
                    "Initials: R.K.\n"
                    "Phone: 9123456789\n"
                    "Address: 8 Marina View, Chennai 600018\n"
                    "Hospital ID: HMD-117\n"
                    "Investigator Name: Dr. Kavita Menon\n"
                    "Site Name: Crescent Institute of Medical Sciences, Chennai\n"
                    "Sponsor Name: Helix Medsystems Pvt Ltd\n\n"
                    "Subject HMD-117 remained admitted for 48 hours following infusion-related symptoms. "
                    "Follow-up note adds steroid administration and sponsor notification evidence."
                ),
            },
            "amendment": {
                "id": "amendment",
                "name": "consent_annexure_v24_redline.docx",
                "type": "Protocol Amendment",
                "source": "Consent amendment queue",
                "confidence": 0.94,
                "risk_level": "Medium",
                "preview": "Consent annexure update with narrower sample retention use.",
                "base_text": "Consent annexure v2.3 allows future unspecified research use.",
                "updated_text": "Consent annexure v2.4 limits use to protocol-defined research and adds withdrawal language.",
                "changes": [
                    {
                        "area": "Consent language",
                        "classification": "Substantive",
                        "impact_level": "Medium",
                        "before": "Future unspecified research use.",
                        "after": "Protocol-defined use with explicit withdrawal language.",
                        "impact": "Tightens future use language and improves participant control.",
                    }
                ],
            },
        },
        "document_classification": {},
        "structured_synopsis": {},
        "protected_view": {
            "source_document_id": "sae",
            "validated": False,
            "validation_summary": "",
            "escalation_status": "Pending reviewer confirmation",
            "category_filters": {"PII": True, "PHI": True},
            "entities": [
                {"label": "patient name", "category": "PII", "value": "R. Kumar", "replacement": "[PATIENT-NAME-001]", "confidence": 0.96, "approved": True},
                {"label": "phone", "category": "PII", "value": "9123456789", "replacement": "[PHONE-001]", "confidence": 0.9, "approved": True},
                {"label": "hospital id", "category": "PHI", "value": "HMD-117", "replacement": "[HOSPITAL-ID-001]", "confidence": 0.9, "approved": True},
            ],
        },
        "sae_review": {
            "patient_profile": "Male subject, 58 years, device evaluation participant.",
            "event": "Infusion-related symptoms leading to 48-hour admission.",
            "seriousness": "Hospitalisation",
            "severity": "Hospitalisation",
            "causality": "Possibly related",
            "action_taken": "Steroid administration and prolonged observation.",
            "outcome": "Stabilised with follow-up evidence recorded.",
            "missing_info": [{"item": "Discharge summary attachment", "resolved": True}],
            "evidence": {"event": "Follow-up note documents admission length and intervention."},
            "reviewer_notes": "Reference case for clean packet generation.",
            "review_packet": "",
        },
        "compare_review": {
            "selected_filter": "All changes",
            "review_packet": "",
        },
        "reviewer_decisions": [],
        "audit_events": [
            _event(
                "Command Dashboard",
                "Seeded case loaded",
                1.0,
                "Visible to reviewer",
                "Completed",
                "NIRNAY-PKT-2026-0415-02",
                "Reference packet loaded for clean demo close.",
            )
        ],
        "export_readiness": {
            "classification": False,
            "protected_view": False,
            "sae_packet": False,
            "compare_packet": False,
            "audit_packet": False,
        },
    },
}


def get_case_library() -> dict:
    return deepcopy(CASE_LIBRARY)
