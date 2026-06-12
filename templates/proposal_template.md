---
template: proposal
version: "1.0"
---

<!-- ====================================================================== -->
<!-- ProposalFlow AI — Professional Proposal Template                       -->
<!-- ====================================================================== -->

<div align="center">

# {{ company_name | default("Your Company Name") }}

**BUSINESS PROPOSAL**

---

| | |
|---|---|
| **Proposal No.** | {{ proposal_number | default("PROP-0000") }} |
| **Date** | {{ date | default("DD/MM/YYYY") }} |
| **Valid Until** | {{ valid_until | default("30 days from issue date") }} |
| **Prepared For** | {{ client_name }} |
| **Prepared By** | {{ prepared_by | default("Account Manager") }} |

</div>

---

## 1. Executive Summary

Dear {{ client_contact_name | default(client_name) }},

Thank you for the opportunity to present this proposal. {{ company_name | default("We") }} {{ executive_summary | default("are pleased to offer our services to address your business needs. This document outlines our understanding of your requirements, our proposed solution, timeline, and investment details.") }}

We are confident that our expertise and approach will deliver measurable value to {{ client_name }}.

---

## 2. Project Understanding

### 2.1 Background

{{ project_background | default("Based on our discovery sessions, we understand that " + client_name + " is seeking a solution to streamline operations and drive growth.") }}

### 2.2 Project Name

**{{ project_name }}**

### 2.3 Scope of Work

{{ scope }}

### 2.4 Objectives

{% if objectives is iterable and objectives is not string %}
{% for objective in objectives %}
- {{ objective }}
{% endfor %}
{% else %}
{{ objectives | default("To be defined during project kickoff.") }}
{% endif %}

---

## 3. Proposed Solution

{{ solution | default("Our proposed solution leverages industry best practices and cutting-edge technology to deliver a comprehensive platform tailored to your requirements.") }}

{% if solution_highlights is defined and solution_highlights %}
### Key Highlights

{% for highlight in solution_highlights %}
- **{{ highlight.title }}**: {{ highlight.description }}
{% endfor %}
{% endif %}

---

## 4. Deliverables

| # | Deliverable | Description | Priority |
|---|-------------|-------------|----------|
{% if deliverables is iterable and deliverables is not string %}
{% for item in deliverables %}
| {{ loop.index }} | {{ item.name | default(item) }} | {{ item.description | default("—") }} | {{ item.priority | default("Standard") }} |
{% endfor %}
{% else %}
| 1 | {{ deliverables }} | As described in scope | Standard |
{% endif %}

---

## 5. Project Timeline

{% if timeline is iterable and timeline is not string %}
| Phase | Description | Duration | Milestone |
|-------|-------------|----------|-----------|
{% for phase in timeline %}
| {{ phase.name | default("Phase " ~ loop.index) }} | {{ phase.description | default("—") }} | {{ phase.duration | default("TBD") }} | {{ phase.milestone | default("—") }} |
{% endfor %}
{% else %}

{{ timeline }}

{% endif %}

{% if total_duration is defined %}
**Estimated Total Duration:** {{ total_duration }}
{% endif %}

---

## 6. Team Composition

{% if team_members is defined and team_members %}
| Role | Name | Responsibility |
|------|------|----------------|
{% for member in team_members %}
| {{ member.role }} | {{ member.name | default("TBD") }} | {{ member.responsibility | default("—") }} |
{% endfor %}
{% else %}
Our dedicated team of professionals will be assigned upon project commencement. The team will include project managers, senior developers, designers, and QA engineers as required by the scope of work.
{% endif %}

---

## 7. Investment Summary

### Pricing Overview

{% if pricing is iterable and pricing is not string %}
| Component | Amount |
|-----------|--------|
{% for item in pricing %}
| {{ item.component | default(item.name | default(item)) }} | {{ item.amount | default("—") }} |
{% endfor %}
{% else %}
{{ pricing }}
{% endif %}

{% if subtotal is defined %}

| | |
|---|---|
| **Subtotal** | {{ subtotal }} |
{% if discount is defined %}| **Discount** | {{ discount }} |{% endif %}
{% if tax is defined %}| **Tax** | {{ tax }} |{% endif %}
| **Total Investment** | **{{ total | default(subtotal) }}** |

{% endif %}

{% if payment_schedule is defined and payment_schedule %}
### Payment Schedule

{% for payment in payment_schedule %}
- **{{ payment.milestone }}**: {{ payment.amount }} ({{ payment.percentage | default("—") }})
{% endfor %}
{% endif %}

---

## 8. Terms & Conditions

{% if terms is defined and terms %}
{% for term in terms %}
{{ loop.index }}. {{ term }}
{% endfor %}
{% else %}
1. **Payment Terms**: Invoices are due within 30 days of receipt unless otherwise agreed.
2. **Scope Changes**: Any changes to the agreed scope will be evaluated and may result in adjustments to the timeline and investment.
3. **Intellectual Property**: All deliverables become the property of {{ client_name }} upon full payment.
4. **Confidentiality**: Both parties agree to maintain the confidentiality of all proprietary information shared during this engagement.
5. **Warranty**: A {{ warranty_period | default("30-day") }} warranty period is included post-delivery for defect resolution.
6. **Cancellation**: Either party may terminate this agreement with {{ notice_period | default("30 days") }} written notice.
7. **Limitation of Liability**: Liability is limited to the total fees paid under this agreement.
{% endif %}

---

## 9. Next Steps

To proceed with this proposal, we recommend the following steps:

{% if next_steps is defined and next_steps %}
{% for step in next_steps %}
{{ loop.index }}. {{ step }}
{% endfor %}
{% else %}
1. Review this proposal and share any questions or feedback.
2. Schedule a follow-up meeting to discuss any clarifications.
3. Sign the proposal and return the acceptance confirmation.
4. Initiate the first payment as per the agreed schedule.
5. Kickoff meeting to align teams and begin Phase 1.
{% endif %}

---

<div align="center">

**{{ company_name | default("Your Company Name") }}**

{{ company_address | default("") }}

{{ company_phone | default("") }} | {{ company_email | default("") }}

{{ company_website | default("") }}

---

*This proposal is valid for {{ validity_days | default(30) }} days from the date of issue.*

*Proposal generated by ProposalFlow AI*

</div>
