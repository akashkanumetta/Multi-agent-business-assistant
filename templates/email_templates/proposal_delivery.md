---
template: email/proposal_delivery
version: "1.0"
---

**Subject:** {{ subject | default("Proposal for " + project_name | default("Your Project") + " — " + company_name | default("Your Company")) }}

---

Dear {{ client_contact_name | default(client_name) }},

Thank you for the opportunity to work together. Please find attached our detailed proposal for **{{ project_name }}**.

### Proposal Summary

| | |
|---|---|
| **Proposal No.** | {{ proposal_number | default("PROP-0000") }} |
| **Project** | {{ project_name }} |
| **Total Investment** | {{ total | default("As detailed in the proposal") }} |
| **Estimated Timeline** | {{ total_duration | default("As detailed in the proposal") }} |
| **Valid Until** | {{ valid_until | default("30 days from today") }} |

### What's Included

{% if deliverables_summary is defined and deliverables_summary %}
{% for item in deliverables_summary %}
- {{ item }}
{% endfor %}
{% else %}
The proposal covers the complete scope of work we discussed, including deliverables, project timeline, team composition, and investment breakdown. Key sections include:

- Executive Summary
- Scope of Work & Objectives
- Proposed Solution
- Deliverables & Timeline
- Investment Summary
- Terms & Conditions
{% endif %}

### Next Steps

{% if next_steps is defined and next_steps %}
{% for step in next_steps %}
{{ loop.index }}. {{ step }}
{% endfor %}
{% else %}
1. Please review the attached proposal at your convenience.
2. Let us know if you have any questions or would like to discuss any section in detail.
3. Once approved, we can sign the agreement and schedule the project kickoff.
{% endif %}

{% if review_meeting is defined and review_meeting %}
I've tentatively blocked **{{ review_meeting }}** for a proposal walkthrough. Please let me know if that works for you.
{% else %}
I'm available to schedule a walkthrough at your convenience to discuss the proposal in detail.
{% endif %}

{% if calendar_link is defined and calendar_link %}
Book a review session: [Schedule a Call]({{ calendar_link }})
{% endif %}

We're excited about the possibility of working with {{ client_name }} and are confident we can deliver outstanding results together.

Warm regards,

**{{ sender_name | default("Account Manager") }}**
{{ sender_title | default("") }}
{{ company_name | default("Your Company") }}
{{ sender_email | default("") }}
{{ sender_phone | default("") }}

---

*Attachment: {{ attachment_name | default(proposal_number | default("PROP-0000") + "_" + project_name | default("Proposal") + ".pdf") }}*
