import pytest
from app import app, db, Bug
import os
from datetime import datetime

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    client = app.test_client()

    with app.app_context():
        db.create_all()
        yield client
        db.drop_all()

def test_update_status(client):
    """Test that a bug's status can be changed."""
    # Create a bug
    bug = Bug(title='Test Bug')
    with app.app_context():
        db.session.add(bug)
        db.session.commit()
        bug_id = bug.id

    # Update the status
    response = client.post(f'/update/{bug_id}', data={'status': 'In Progress'})
    assert response.status_code == 302 # Redirect

    # Verify the change
    with app.app_context():
        updated_bug = Bug.query.get(bug_id)
        assert updated_bug.status == 'In Progress'

def test_update_status_to_done(client):
    """Test that setting status to 'Done' sets the completion date."""
    # Create a bug
    bug = Bug(title='Another Test Bug')
    with app.app_context():
        db.session.add(bug)
        db.session.commit()
        bug_id = bug.id

    # Update the status to Done
    response = client.post(f'/update/{bug_id}', data={'status': 'Done'})
    assert response.status_code == 302

    # Verify the completion date is set
    with app.app_context():
        updated_bug = Bug.query.get(bug_id)
        assert updated_bug.status == 'Done'
        assert updated_bug.completion_date is not None
        assert isinstance(updated_bug.completion_date, datetime)

def test_update_status_from_done(client):
    """Test that changing status from 'Done' clears the completion date."""
    # Create a bug that is already 'Done'
    bug = Bug(title='Finished Bug', status='Done', completion_date=datetime.utcnow())
    with app.app_context():
        db.session.add(bug)
        db.session.commit()
        bug_id = bug.id

    # Update the status away from Done
    response = client.post(f'/update/{bug_id}', data={'status': 'To Do'})
    assert response.status_code == 302

    # Verify the completion date is cleared
    with app.app_context():
        updated_bug = Bug.query.get(bug_id)
        assert updated_bug.status == 'To Do'
        assert updated_bug.completion_date is None
