---
template: email/follow_up
version: "1.0"
---

**Subject:** {{ subject | default("Following Up — " + project_name | default("Our Recent Conversation")) }}

---

Dear {{ client_contact_name | default(client_name) }},

I hope you're doing well. I wanted to follow up on {{ follow_up_context | default("our recent conversation about " + project_name | default("the potential collaboration")) }}.

{% if previous_meeting_date is defined and previous_meeting_date %}
Since our meeting on {{ previous_meeting_date }}, I've been giving further thought to the points you raised, particularly around {{ key_discussion_points | default("your requirements and how we can best address them") }}.
{% endif %}

{% if action_items is defined and action_items %}
As discussed, here's a summary of the action items:

{% for item in action_items %}
- {% if item.status is defined %}[{{ item.status }}] {% endif %}{{ item.description | default(item) }}
{% endfor %}
{% endif %}

{% if additional_info is defined and additional_info %}
I also wanted to share some additional information that may be helpful:

{{ additional_info }}
{% endif %}

{% if proposal_sent is defined and proposal_sent %}
I trust you've had a chance to review the proposal we shared on {{ proposal_sent_date | default("the previous date") }}. I'd be happy to walk you through any section in detail or address any questions your team may have.
{% else %}
We're currently preparing {{ next_deliverable | default("a detailed proposal") }} based on our discussions and expect to share it with you {{ expected_delivery | default("shortly") }}.
{% endif %}

Would you have {{ meeting_duration | default("15–20 minutes") }} this week to reconnect? I'm happy to work around your schedule.

{% if calendar_link is defined and calendar_link %}
You can book a time here: [Schedule a Call]({{ calendar_link }})
{% endif %}

Thank you for your time, and I look forward to hearing from you.

Best regards,

**{{ sender_name | default("Account Manager") }}**
{{ sender_title | default("") }}
{{ company_name | default("Your Company") }}
{{ sender_email | default("") }}
{{ sender_phone | default("") }}
