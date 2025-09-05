from jinja2 import Template

_tpl = Template(r"""
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:680px;margin:0 auto;font-family:Arial,Helvetica,sans-serif;">
  <tr><td style="padding:16px 0;text-align:center;">
    <div style="font-size:24px;font-weight:700;">Boca AM</div>
    <div style="font-size:13px;color:#666;">Your quick, useful update for {{ date_str }}</div>
  </td></tr>

  {% if weather %}
  <tr><td style="padding:16px;background:#f7f7f7;border-radius:8px;">
    <div style="font-weight:700;margin-bottom:8px;">Weather</div>
    <ul style="margin:0;padding-left:18px;">
      {% for p in weather %}
      <li><strong>{{ p.name }}</strong>: {{ p.shortForecast }} ({{ p.temperature }}°{{ p.temperatureUnit }})</li>
      {% endfor %}
    </ul>
  </td></tr>
  <tr><td style="height:12px"></td></tr>
  {% endif %}

  {% if today %}
  <tr><td style="padding:16px;background:#fff;border:1px solid #eee;border-radius:8px;">
    <div style="font-weight:700;margin-bottom:8px;">Today in Boca</div>
    <ol style="margin:0;padding-left:18px;">
      {% for e in today %}
      <li><a href="{{ e.link }}">{{ e.title }}</a> <span style="color:#888;">— {{ e.source }}</span></li>
      {% endfor %}
    </ol>
  </td></tr>
  <tr><td style="height:12px"></td></tr>
  {% endif %}

  {% if safety %}
  <tr><td style="padding:16px;background:#fff;border:1px solid #eee;border-radius:8px;">
    <div style="font-weight:700;margin-bottom:8px;">Public Safety</div>
    <ul style="margin:0;padding-left:18px;">
      {% for e in safety %}
      <li><a href="{{ e.link }}">{{ e.title }}</a> <span style="color:#888;">— {{ e.source }}</span></li>
      {% endfor %}
    </ul>
  </td></tr>
  <tr><td style="height:12px"></td></tr>
  {% endif %}

  {% if tides %}
  <tr><td style="padding:16px;background:#f7f7f7;border-radius:8px;">
    <div style="font-weight:700;margin-bottom:8px;">Tides (Boca Raton)</div>
    <ul style="margin:0;padding-left:18px;">
      {% for t in tides %}
      <li>{{ t.t }} — {{ t.type }} {{ t.v }} ft</li>
      {% endfor %}
    </ul>
  </td></tr>
  <tr><td style="height:12px"></td></tr>
  {% endif %}

  {% if food %}
  <tr><td style="padding:16px;background:#fff;border:1px solid #eee;border-radius:8px;">
    <div style="font-weight:700;margin-bottom:8px;">Openings & Eats</div>
    <ul style="margin:0;padding-left:18px;">
      {% for e in food %}
      <li><a href="{{ e.link }}">{{ e.title }}</a> <span style="color:#888;">— {{ e.source }}</span></li>
      {% endfor %}
    </ul>
  </td></tr>
  {% endif %}

  <tr><td style="padding:24px 0;text-align:center;color:#888;font-size:12px;">
    You’re receiving Boca AM because you subscribed.
    <a href="{{ unsubscribe_url }}">Unsubscribe</a> •
    <a href="{{ manage_prefs_url }}">Manage preferences</a>
  </td></tr>
</table>
""")

def render_email(context: dict) -> str:
    """
    context keys:
      date_str, weather, today, safety, tides, food, unsubscribe_url, manage_prefs_url
    """
    return _tpl.render(**context)
