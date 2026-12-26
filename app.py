import os
from flask import Flask, request, render_template_string, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# In Docker we'll set DATABASE_URL (Postgres). Locally it falls back to SQLite.
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", "sqlite:///grades.db"
)
db = SQLAlchemy(app)


class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    maths = db.Column(db.Float, nullable=False)
    english = db.Column(db.Float, nullable=False)
    science = db.Column(db.Float, nullable=False)
    total = db.Column(db.Float, nullable=False)
    average = db.Column(db.Float, nullable=False)
    grade = db.Column(db.String(2), nullable=False)


with app.app_context():
    db.create_all()


def get_grade(average):
    if average >= 70:
        return "A"
    elif average >= 60:
        return "B"
    elif average >= 50:
        return "C"
    elif average >= 45:
        return "D"
    elif average >= 40:
        return "E"
    return "F"


PAGE = """
<!doctype html>
<title>Student Grade Calculator</title>
<h1>Student Grade Calculator</h1>
{% if error %}<p style="color:red">{{ error }}</p>{% endif %}
<form method="post">
  <input name="name" placeholder="Student name" required>
  <input name="maths" type="number" step="any" placeholder="Maths" required>
  <input name="english" type="number" step="any" placeholder="English" required>
  <input name="science" type="number" step="any" placeholder="Science" required>
  <button type="submit">Calculate</button>
</form>
<h2>Saved results</h2>
<table border="1" cellpadding="6">
  <tr><th>Name</th><th>Maths</th><th>English</th><th>Science</th>
      <th>Total</th><th>Average</th><th>Grade</th></tr>
  {% for r in results %}
  <tr><td>{{ r.name }}</td><td>{{ r.maths }}</td><td>{{ r.english }}</td>
      <td>{{ r.science }}</td><td>{{ r.total }}</td>
      <td>{{ "%.1f"|format(r.average) }}</td><td>{{ r.grade }}</td></tr>
  {% endfor %}
</table>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        try:
            scores = [float(request.form[k]) for k in ("maths", "english", "science")]
            if not name:
                error = "Please enter a name."
            elif any(s < 0 or s > 100 for s in scores):
                error = "Scores must be between 0 and 100."
        except (ValueError, KeyError):
            error = "Scores must be numbers."

        if error is None:
            total = sum(scores)
            average = total / 3
            db.session.add(Result(
                name=name, maths=scores[0], english=scores[1], science=scores[2],
                total=total, average=average, grade=get_grade(average),
            ))
            db.session.commit()
            return redirect(url_for("index"))

    results = Result.query.order_by(Result.id.desc()).all()
    return render_template_string(PAGE, results=results, error=error)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)