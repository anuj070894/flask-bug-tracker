import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

# Get the absolute path of the project directory
basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
# Configure the SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'bugs.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Define the Bug model
class Bug(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='To Do')
    report_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    completion_date = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f'<Bug {self.title}>'

# Main route to display all bugs
@app.route('/')
def index():
    bugs = Bug.query.all()
    return render_template('index.html', bugs=bugs)

# Route to add a new bug
@app.route('/add', methods=['POST'])
def add_bug():
    title = request.form.get('title')
    new_bug = Bug(title=title)
    db.session.add(new_bug)
    db.session.commit()
    return redirect(url_for('index'))

# Route to update a bug's status
@app.route('/update/<int:id>', methods=['POST'])
def update_bug(id):
    bug = Bug.query.get_or_404(id)
    new_status = request.form.get('status')
    bug.status = new_status
    if new_status == 'Done':
        bug.completion_date = datetime.utcnow()
    else:
        bug.completion_date = None
    db.session.commit()
    return redirect(url_for('index'))

# Route to delete a bug
@app.route('/delete/<int:id>', methods=['POST'])
def delete_bug(id):
    bug = Bug.query.get_or_404(id)
    db.session.delete(bug)
    db.session.commit()
    return redirect(url_for('index'))

# Route to edit a bug's title
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_bug(id):
    bug = Bug.query.get_or_404(id)
    if request.method == 'POST':
        new_title = request.form.get('title')
        if new_title:
            bug.title = new_title
            db.session.commit()
        return redirect(url_for('index'))
    return render_template('edit_bug.html', bug=bug)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
