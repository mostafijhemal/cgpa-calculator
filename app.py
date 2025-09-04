from flask import Flask, render_template, request, redirect, url_for, flash
from calculator import compute_cgpa, normalize_gpa
from collections import defaultdict
from itertools import zip_longest

app = Flask(__name__)
app.config['SECRET_KEY'] = 'change-this-secret-key'

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        semesters = request.form.getlist('semester[]')
        course_codes = request.form.getlist('course_code[]')
        credits = request.form.getlist('credit[]')
        grades = request.form.getlist('gpa[]')
        gpa_alts = request.form.getlist('gpa_alt[]')

        # Use zip_longest so we don't silently drop mismatched lengths
        rows = list(zip_longest(course_codes, credits, grades, gpa_alts, semesters, fillvalue=''))
        courses = []
        for i, (code, cr, grade_sel, grade_alt, sem) in enumerate(rows, start=1):
            cr = (cr or '').strip()
            # choose alt if provided, otherwise selected grade/value
            gp_raw = (grade_alt or '').strip() or (grade_sel or '').strip()
            if cr == '' and gp_raw == '':
                # empty row, skip
                continue
            try:
                credit = float(cr)
            except Exception:
                flash(f'Row {i}: invalid credit value.', 'danger')
                return redirect(url_for('index'))
            if credit <= 0:
                flash(f'Row {i}: credit must be greater than 0.', 'danger')
                return redirect(url_for('index'))
            # normalize GPA/grade to numeric
            gpa_num = normalize_gpa(gp_raw)
            if gpa_num < 0:
                flash(f'Row {i}: invalid GPA/grade.', 'danger')
                return redirect(url_for('index'))
            sem_label = sem.strip() if (sem or '').strip() else 'Unspecified'
            courses.append({'course_code': code.strip() if code else '','credit': credit, 'gpa': gpa_num, 'gpa_raw': gp_raw, 'semester': sem_label})

        if not courses:
            flash('Please enter at least one course with credit and GPA/grade.', 'warning')
            return redirect(url_for('index'))

        # group by semester
        sem_data = defaultdict(list)
        for c in courses:
            sem_data[c['semester']].append(c)

        sem_results = {}
        for sem, sem_courses in sem_data.items():
            stats = compute_cgpa(sem_courses, scale=4.0)
            sem_results[sem] = {
                'cgpa': round(stats.get('cgpa', 0), 3),
                'total_credits': round(stats.get('total_credits', 3) if isinstance(stats.get('total_credits', 3), (int,float)) else stats.get('total_credits', 0), 3),
                'weighted_sum': round(stats.get('weighted_sum', 0), 3),
                'courses': sem_courses
            }

        overall_stats = compute_cgpa(courses, scale=4.0)
        overall = {
            'cgpa': round(overall_stats.get('cgpa', 0), 3),
            'total_credits': round(overall_stats.get('total_credits', 0), 3),
            'weighted_sum': round(overall_stats.get('weighted_sum', 0), 3)
        }

        return render_template('result.html', sem_results=sem_results, overall=overall)

    return render_template('index.html')


if __name__ == '__main__':
    app.run(debug=True)
