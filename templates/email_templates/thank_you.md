---
template: email/thank_you
version: "1.0"
---

**Subject:** {{ subject | default("Thank You — " + company_name | default("Your Company")) }}

---

Dear {{ client_contact_name | default(client_name) }},

{% if thank_you_context == "meeting" %}
Thank you for taking the time to meet with us{% if meeting_date is defined %} on {{ meeting_date }}{% endif %}. It was a pleasure learning more about {{ client_name }}'s goals and discussing how we can support your vision for **{{ project_name | default("the project") }}**.

The insights you shared about {{ key_topics | default("your requirements and priorities") }} were incredibly valuable, and we're confident that we can tailor a solution that aligns perfectly with your objectives.

{% if follow_up_actions is defined and follow_up_actions %}
As a follow-up, here are the agreed next steps:

{% for action in follow_up_actions %}
{{ loop.index }}. {{ action }}
{% endfor %}
{% endif %}

{% elif thank_you_context == "proposal_acceptance" %}
We are thrilled that {{ client_name }} has chosen to move forward with our proposal for **{{ project_name }}**. Thank you for your trust and confidence in our team.

Here's what happens next:

{% if onboarding_steps is defined and onboarding_steps %}
{% for step in onboarding_steps %}
{{ loop.index }}. {{ step }}
{% endfor %}
{% else %}
1. We will prepare the formal agreement and send it for your review and signature.
2. Upon signing, we will initiate the onboarding process and assign your dedicated project team.
3. A kickoff meeting will be scheduled within {{ kickoff_timeframe | default("5 business days") }} to align on priorities and milestones.
{% endif %}

{% elif thank_you_context == "project_completion" %}
As we wrap up the **{{ project_name }}** engagement, I wanted to take a moment to express our sincere gratitude for the opportunity to work with {{ client_name }}.

It has been a rewarding experience collaborating with your team, and we're proud of what we've accomplished together. {{ project_highlights | default("") }}

{% if feedback_link is defined and feedback_link %}
We'd love to hear your feedback on the experience: [Share Your Feedback]({{ feedback_link }})
{% endif %}

{% else %}
Thank you for your time and the opportunity to connect with {{ client_name }}. We truly appreciate your interest and look forward to exploring how we can work together on **{{ project_name | default("future initiatives") }}**.
{% endif %}

{% if testimonial_request is defined and testimonial_request %}
If you've been happy with our work, we'd be grateful for a brief testimonial or referral — it helps us continue to serve clients like {{ client_name }}.
{% endif %}

Please don't hesitate to reach out if you need anything at all. We're always here to help.

With gratitude,

**{{ sender_name | default("Account Manager") }}**
{{ sender_title | default("") }}
{{ company_name | default("Your Company") }}
{{ sender_email | default("") }}
{{ sender_phone | default("") }}
{% if company_website is defined %}{{ company_website }}{% endif %}
