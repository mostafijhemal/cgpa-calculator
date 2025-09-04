GRADE_TO_GPA = {
    "A+": 4.00,
    "A": 3.75,
    "A-": 3.50,
    "B+": 3.25,
    "B": 3.00,
    "B-": 2.75,
    "C+": 2.50,
    "C": 2.25,
    "D": 2.00,
}

def normalize_gpa(gpa_or_grade):
    if gpa_or_grade is None:
        return -1.0
    try:
        val = str(gpa_or_grade).strip()
        if val == '':
            return -1.0
        if val.upper() in GRADE_TO_GPA:
            return GRADE_TO_GPA[val.upper()]
        return float(val)
    except Exception:
        return -1.0

def compute_cgpa(courses, scale=4.0):
    total_credits = 0.0
    weighted_sum = 0.0
    for c in courses:
        credit = float(c.get('credit', 0))
        gpa = float(c.get('gpa', 0))
        if credit > 0 and 0 <= gpa <= scale:
            total_credits += credit
            weighted_sum += credit * gpa
    cgpa = (weighted_sum / total_credits) if total_credits > 0 else 0.0
    return {'cgpa': cgpa, 'total_credits': total_credits, 'weighted_sum': weighted_sum}
