import os
import pickle

import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.pkl"), "rb") as f:
    model = pickle.load(f)

# CHECK THESE: the codes must match the encoding used in your training notebook.
# These assume LabelEncoder (alphabetical order).
CHOICES = {
    "Fuel_Type": {"CNG": 0, "Diesel": 1, "Electric": 2, "LPG": 3, "Petrol": 4},
    "Transmission": {"Automatic": 0, "Manual": 1},
    "Owner_Type": {"First": 0, "Fourth & Above": 1, "Second": 2, "Third": 3},
}

# name, label, example, step
FIELDS = [
    ("Brand", "Brand code", "10", "1"),
    ("Model", "Model code", "50", "1"),
    ("Year", "Year of manufacture", "2018", "1"),
    ("Kilometers_Driven", "Kilometres driven", "40000", "1"),
    ("Fuel_Type", "Fuel type", "", ""),
    ("Transmission", "Transmission", "", ""),
    ("Owner_Type", "Owner", "", ""),
    ("Mileage", "Mileage (kmpl)", "18", "any"),
    ("Engine", "Engine (CC)", "1200", "any"),
    ("Power", "Power (bhp)", "85", "any"),
    ("Seats", "Seats", "5", "1"),
]

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Used car price estimator</title>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700&display=swap" rel="stylesheet">
<style>
  :root{--navy:#14213d;--teal:#0f766e;--amber:#ffb703;--mist:#eef4f6;--white:#fff;--red:#b42318}
  *{box-sizing:border-box}
  body{margin:0;font-family:Sora,system-ui,sans-serif;color:var(--navy);
       background:linear-gradient(var(--navy) 0 300px,var(--mist) 300px)}
  main{max-width:820px;margin:auto;padding:40px 16px}
  h1{color:var(--white);font-size:2rem;margin:0 0 8px}
  header p{color:#cbd5e1;margin:0 0 28px}
  .road{height:6px;margin-bottom:24px;
        background:repeating-linear-gradient(90deg,var(--amber) 0 32px,transparent 32px 52px)}
  form,.result{background:var(--white);border-radius:14px;padding:28px;
       box-shadow:0 12px 30px rgba(20,33,61,.18)}
  form{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:18px}
  label{display:block;font-size:.85rem;font-weight:600;margin-bottom:6px}
  input,select{width:100%;padding:11px;font:inherit;color:inherit;background:var(--mist);
       border:2px solid transparent;border-radius:8px}
  input:focus,select:focus{outline:none;border-color:var(--teal);background:var(--white)}
  button{grid-column:1/-1;padding:15px;font:inherit;font-weight:700;border:0;border-radius:8px;
       background:var(--amber);color:var(--navy);cursor:pointer}
  button:hover{background:var(--teal);color:var(--white)}
  button:focus-visible{outline:3px solid var(--teal);outline-offset:2px}
  .result{margin-bottom:20px;border-left:10px solid var(--teal)}
  .result strong{display:block;font-size:2.2rem;color:var(--teal)}
  .error{border-color:var(--red);color:var(--red)}
</style>
</head>
<body>
<main>
  <header>
    <h1>Used car price estimator</h1>
    <p>Enter the car's details to get an estimated resale price.</p>
    <div class="road"></div>
  </header>
  {% if price %}<div class="result">Estimated price<strong>{{ price }}</strong></div>{% endif %}
  {% if error %}<div class="result error">{{ error }}</div>{% endif %}
  <form method="post">
    {% for name, label, example, step in fields %}
    <div>
      <label for="{{ name }}">{{ label }}</label>
      {% if name in choices %}
      <select id="{{ name }}" name="{{ name }}">
        {% for option in choices[name] %}
        <option {% if values.get(name) == option %}selected{% endif %}>{{ option }}</option>
        {% endfor %}
      </select>
      {% else %}
      <input id="{{ name }}" name="{{ name }}" type="number" min="0" step="{{ step }}"
             placeholder="e.g. {{ example }}" value="{{ values.get(name, '') }}" required>
      {% endif %}
    </div>
    {% endfor %}
    <button type="submit">Estimate price</button>
  </form>
</main>
</body>
</html>"""


@app.route("/", methods=["GET", "POST"])
def home():
    price = error = None
    values = request.form
    if request.method == "POST":
        try:
            row = {
                name: CHOICES[name][values[name]] if name in CHOICES else float(values[name])
                for name, *_ in FIELDS
            }
            data = pd.DataFrame([row])[list(model.feature_names_in_)]
            result = float(model.predict(data)[0])
            if result > 0:
                price = f"{result:,.0f}"
            else:
                error = "The model returned a negative price for these details. Check the values and codes."
        except (KeyError, ValueError):
            error = "Fill in every field with a valid number."
    return render_template_string(PAGE, fields=FIELDS, choices=CHOICES, values=values,
                                  price=price, error=error)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))