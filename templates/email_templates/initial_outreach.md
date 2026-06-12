---
template: email/initial_outreach
version: "1.0"
---

**Subject:** {{ subject | default("Exploring a Partnership Opportunity — " + company_name | default("Your Company")) }}

---

Dear {{ client_contact_name | default(client_name) }},

I hope this message finds you well. My name is {{ sender_name | default("Account Manager") }}, and I'm reaching out from **{{ company_name | default("Your Company") }}**.

{% if referral_source is defined and referral_source %}
{{ referral_source }} recommended that I connect with you regarding your upcoming initiatives.
{% else %}
We've been following {{ client_name }}'s recent work in {{ client_industry | default("your industry") }} and are impressed by the progress your team has made.
{% endif %}

At {{ company_name | default("our company") }}, we specialize in {{ company_specialization | default("delivering tailored solutions that help businesses streamline operations and accelerate growth") }}. We've worked with organizations similar to yours and have consistently delivered measurable results, including:

{% if value_propositions is defined and value_propositions %}
{% for vp in value_propositions %}
- {{ vp }}
{% endfor %}
{% else %}
- Reduced operational overhead by up to 40%
- Accelerated time-to-market for key deliverables
- Improved team productivity through intelligent automation
{% endif %}

I'd love to learn more about {{ client_name }}'s current challenges and explore how we might support your goals. Would you be open to a brief {{ meeting_duration | default("15-minute") }} call this week or next?

{% if calendar_link is defined and calendar_link %}
Feel free to book a time that works for you: [Schedule a Call]({{ calendar_link }})
{% else %}
Please let me know a time that works, and I'll send a calendar invite right away.
{% endif %}

Looking forward to connecting.

Best regards,

**{{ sender_name | default("Account Manager") }}**
{{ sender_title | default("") }}
{{ company_name | default("Your Company") }}
{{ sender_email | default("") }}
{{ sender_phone | default("") }}
{% if company_website is defined %}{{ company_website }}{% endif %}
