from flask import Flask, render_template, redirect, request, url_for
from flask import current_app as app

from .models import * 


@app.route('/')
def home():
    return render_template('index.html')

@app.route("/login",methods=["GET","POST"]) 
def login():
    if request.method == "POST":
        username = request.form.get("username")
        pwd = request.form.get("pwd")
        this_user = User.query.filter_by(username=username).first() 
        if this_user:
            if this_user.password == pwd:
                if this_user.type == "admin":
                    return redirect(url_for('admin_dashboard'))
                else:
                    return redirect(url_for('user_dashboard'))
            else:
                return "Password is incorrect"
        else:
            return "User doesn't exist"
    
    return render_template("login.html")

@app.route("/register",methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form.get("email")
        pwd = request.form.get("pwd")
        full_name = request.form.get("name")
        qualification = request.form.get("qualification")
        # dob = request.form.get('dob')
        this_user = User.query.filter_by(username=username).first()
        if this_user:
            return "User already exist"
        else:
            new_user = User(username=username,password=pwd,full_name=full_name,qualification=qualification) 
            db.session.add(new_user)
            db.session.commit()
            return redirect("/login")
        
    return render_template("register.html")

@app.route("/admin/dashboard")
def admin_dashboard():
    return render_template("admin_dashboard.html")

@app.route("/admin/subjects")
def admin_subjects():
    subjects = Subject.query.all()
    return render_template('subject_list.html', subjects=subjects, admin=True)

@app.route('/admin/subjects/create', methods=['GET', 'POST'])
def create_subject():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        subject = Subject(name=name, description=description)
        db.session.add(subject)
        db.session.commit()
        return redirect(url_for('admin_subjects'))
    return render_template('subject_list.html', create=True)

@app.route('/admin/subjects/<int:subject_id>/edit', methods=['GET', 'POST'])
def edit_subject(subject_id):
    subject = Subject.query.get(subject_id)
    if request.method == 'POST':
        subject.name = request.form.get('name')
        subject.description = request.form.get('description')
        db.session.commit()
        return redirect(url_for('admin_subjects'))
    return render_template('edit_subject.html', subject=subject)

@app.route('/admin/subjects/<int:subject_id>/delete')
def delete_subject(subject_id):
    subject = Subject.query.get(subject_id)
    db.session.delete(subject)
    db.session.commit()
    return redirect(url_for('admin_subjects'))

@app.route('/admin/chapters/<int:subject_id>')
def admin_chapters(subject_id):
    subject = Subject.query.get(subject_id)
    chapters = Chapter.query.filter_by(subject_id=subject_id).all()
    return render_template('chapter_list.html', subject=subject, chapters=chapters)

@app.route('/admin/chapters/<int:subject_id>/create', methods=['GET', 'POST'])
def create_chapter(subject_id):
    subject = Subject.query.get(subject_id)
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        chapter = Chapter(name=name, description=description, subject_id=subject_id)
        db.session.add(chapter)
        db.session.commit()
        return redirect(url_for('admin_chapters', subject_id=subject_id))

    return render_template('chapter_list.html', create=True, subject=subject)

@app.route('/admin/chapters/<int:chapter_id>/edit', methods=['GET', 'POST'])
def edit_chapter(chapter_id):
    chapter = Chapter.query.get(chapter_id)
    if request.method == 'POST':
        chapter.name = request.form.get('name')
        chapter.description = request.form.get('description')
        db.session.commit()
        return redirect(url_for('admin_chapters', subject_id=chapter.subject_id))
    return render_template('edit_chapter.html', chapter=chapter)

@app.route('/admin/chapters/<int:chapter_id>/delete')
def delete_chapter(chapter_id):
    chapter = Chapter.query.get(chapter_id)
    subject_id = chapter.subject_id
    db.session.delete(chapter)
    db.session.commit()
    return redirect(url_for('admin_chapters', subject_id=subject_id))

@app.route('/admin/quizzes/<int:chapter_id>')
def admin_quizzes(chapter_id):
    chapter = Chapter.query.get(chapter_id)
    quizzes = Quiz.query.filter_by(chapter_id=chapter_id).all()
    return render_template('quiz_list.html', chapter=chapter, quizzes=quizzes)

@app.route('/admin/quizzes/<int:chapter_id>/create', methods=['GET', 'POST'])
def create_quiz(chapter_id):
    if request.method == 'POST':
        name = request.form.get('name')
        time_duration = request.form.get('time_duration')  # in minutes
        remarks = request.form.get('remarks')
        quiz = Quiz(name=name,chapter_id=chapter_id,date_of_quiz=datetime.utcnow(),time_duration=int(time_duration) if time_duration else 0,remarks=remarks)
        db.session.add(quiz)
        db.session.commit()
        return redirect(url_for('admin_quizzes', chapter_id=chapter_id))
    return render_template('quiz_create.html')

@app.route('/admin/quizzes/<int:quiz_id>/edit', methods=['GET', 'POST'])
def edit_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if request.method == 'POST':
        quiz.name = request.form.get('name')
        quiz.time_duration = int(request.form.get('time_duration'))
        quiz.remarks = request.form.get('remarks')
        db.session.commit()
        return redirect(url_for('admin_quizzes', chapter_id=quiz.chapter_id))
    return render_template('edit_quiz.html', quiz=quiz)

@app.route('/admin/quizzes/<int:quiz_id>/delete')
def delete_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    chapter_id = quiz.chapter_id
    db.session.delete(quiz)
    db.session.commit()
    return redirect(url_for('admin_quizzes', chapter_id=chapter_id))

@app.route('/admin/questions/<int:quiz_id>')
def admin_questions(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    return render_template('question_create.html', quiz=quiz, questions=questions)

@app.route('/admin/questions/<int:quiz_id>/create', methods=['GET', 'POST'])
def create_question(quiz_id):
    if request.method == 'POST':
        question_statement = request.form.get('question_statement')
        option_a = request.form.get('option_a')
        option_b = request.form.get('option_b')
        option_c = request.form.get('option_c')
        option_d = request.form.get('option_d')
        correct_option = request.form.get('correct_option')

        question = Question(
            quiz_id=quiz_id,
            question_statement=question_statement,
            option_a=option_a,
            option_b=option_b,
            option_c=option_c,
            option_d=option_d,
            correct_option=correct_option
        )
        db.session.add(question)
        db.session.commit()
        return redirect(url_for('admin_questions', quiz_id=quiz_id))
    return render_template('question_create.html', quiz=Quiz.query.get(quiz_id))

@app.route('/admin/questions/<int:question_id>/edit', methods=['GET', 'POST'])
def edit_question(question_id):
    question = Question.query.get(question_id)
    if request.method == 'POST':
        question.question_statement = request.form.get('question_statement')
        question.option_a = request.form.get('option_a')
        question.option_b = request.form.get('option_b')
        question.option_c = request.form.get('option_c')
        question.option_d = request.form.get('option_d')
        question.correct_option = request.form.get('correct_option')
        db.session.commit()
        return redirect(url_for('admin_questions', quiz_id=question.quiz_id))
    return render_template('edit_question.html', question=question)

@app.route('/admin/questions/<int:question_id>/delete')
def delete_question(question_id):
    question = Question.query.get(question_id)
    quiz_id = question.quiz_id
    db.session.delete(question)
    db.session.commit()
    return redirect(url_for('admin_questions', quiz_id=quiz_id))

# User

@app.route('/user/dashboard')
def user_dashboard():
    subjects = Subject.query.all()
    return render_template('user_dashboard.html', subjects=subjects)

@app.route('/user/chapters/<int:subject_id>')
def user_chapters(subject_id):
    chapters = Chapter.query.filter_by(subject_id=subject_id).all()
    return render_template('chapter_list.html', chapters=chapters, user=True)

@app.route('/user/quizzes/<int:chapter_id>')
def user_quizzes(chapter_id):
    quizzes = Quiz.query.filter_by(chapter_id=chapter_id).all()
    return render_template('quiz_list.html', quizzes=quizzes, user=True)

@app.route('/user/quizzes/<int:quiz_id>/attempt', methods=['GET', 'POST'])
def attempt_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz_id).all()

    if request.method == 'POST':
        correct_count = 0
        for q in questions:
            chosen_option = request.form.get(f"question_{q.id}")
            if chosen_option == q.correct_option:
                correct_count += 1
        
        score = Score(
            quiz_id=quiz_id,
            total_scored=correct_count
        )
        db.session.add(score)
        db.session.commit()
        return redirect(url_for('view_score', score_id=score.id))

    return render_template('attempt_quiz.html', quiz=quiz, questions=questions)

@app.route('/user/score/<int:score_id>')
def view_score(score_id):
    score = Score.query.get(score_id)
    return render_template('view_score.html', score=score)
