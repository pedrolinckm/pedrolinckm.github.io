---
layout: archive
title: "CV"
permalink: /cv/
author_profile: true
redirect_from:
  - /resume
---

{% include base_path %}

Education
======
* Ph.D in Physics, Universidade Federal de Pernambuco, 2028 (expected)
* M.S. in Mathematics, Universidade Federal de Pernambuco, 2023
* B.S. in Physics, Universidade Federal de Pernambuco, 2023
* B.S. in Mathematics, Universidade Federal de Pernambuco, 2020

Work experience
======
* 2024-2026: Substitute Professor (contract ended in December 2026)
  * Physics Department, Universidade Federal de Pernambuco
  
* 2020-2021: Substitute Professor
  * Mathematics Department, Universidade Federal de Pernambuco
  
Publications
======
  <ul>{% for post in site.publications reversed %}
  {% if post.category == "inpreparation" %}
    {% continue %}
  {% endif %}
  {% include archive-single-cv.html %}
{% endfor %}</ul>
  
Talks
======
  <ul>{% for post in site.talks reversed %}
    {% include archive-single-talk-cv.html  %}
  {% endfor %}</ul>
  
Teaching
======
  {% assign teaching_sorted = site.teaching | sort: "date" | reverse %}
  <ul>{% for post in teaching_sorted %}
    {% include archive-single-cv.html %}
  {% endfor %}
  {% for c in site.data.teaching_other.past_courses %}
    <li>{{ c.title }}, {% if c.department == "math" %}Mathematics{% else %}Physics{% endif %} Department, UFPE, {{ c.semesters }}</li>
  {% endfor %}</ul>
