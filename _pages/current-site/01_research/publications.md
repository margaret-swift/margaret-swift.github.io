---
permalink: /publications/
title: "Publication List"
author_profile: true
---


{% assign sorted_pubs = site.data.publications | sort: "year" | reverse %}
{% assign previous_year = "" %}

<p>
  You can also find my publications on
<a href="https://scholar.google.com/citations?hl=en&user=3gndBU4AAAAJ" target="_blank" rel="noopener noreferrer">Google Scholar</a>  and
  <a href="https://orcid.org/0000-0001-7913-1879" target="_blank" rel="noopener noreferrer">ORCID</a>.
</p>

<!-- ALL PUBLICATIONS IN REVERSE CHRON ORDER -->

{% for pub in sorted_pubs %}

  {% assign current_year = pub.year | append: "" %}

  {% if current_year != previous_year %}
<h2 class="publication-year">{{ current_year }}</h2>
    {% assign previous_year = current_year %}
  {% endif %}

  <div class="publication-entry">

<div class="publication-title">
  {{ pub.title | escape }}
  
{% if pub.status != "" %}
<span class="publication-status status-{{ pub.status | downcase | slugify }}">
  {{ pub.status | escape }}
</span>
{% endif %}
    </div>

<div class="publication-details">
  {{ pub.authors_display }}
  {% if pub.year != 0 %}({{ pub.year }}).{% endif %}
  {% if pub.journal != "" %}
    <em>{{ pub.journal | escape }}</em>.
  {% endif %}
</div>

{% if pub.url != "" %}
<div class="publication-doi">
  <a href="{{ pub.url | escape }}"
     target="_blank"
     rel="noopener noreferrer">
    {% if pub.doi != "" %}
      DOI: {{ pub.doi | escape }}
    {% else %}
      View Publication
    {% endif %}
  </a>
</div>
{% endif %}

  </div>

{% endfor %}