# Nalanda College Assistant (EduBot)

## Project Overview

Nalanda College Assistant is an intelligent college enquiry
chatbot developed as an MCA academic capstone project.

The system provides automated responses to common student
questions and allows administrators to manage college
information through a dedicated admin dashboard.

## Objectives

- Provide automated responses to student enquiries.
- Reduce repetitive administrative work.
- Understand different phrasings of student questions.
- Maintain a centralized FAQ knowledge base.
- Collect student feedback and unresolved questions.
- Improve information accessibility.

## Student Module

- Interactive chatbot interface
- Clickable suggested questions
- Natural Language Processing
- Spelling correction
- Synonym recognition
- Course-related conversational context
- Dynamic follow-up suggestions
- Detailed NLP analysis
- Student feedback and ratings
- Student enquiry form
- New chat functionality
- Expandable chatbot interface

## Admin Module

- Secure admin authentication
- Remember-me functionality
- Dynamic dashboard statistics
- Add, edit and delete FAQs
- Manage alternative question phrasings
- Review unanswered student questions
- Convert unanswered questions into FAQs
- View student feedback
- Manage student enquiries
- Update enquiry status

## Technologies Used

| Technology | Purpose |
|------------|---------|
| Python | Backend programming |
| Flask | Web application framework |
| HTML | Webpage structure |
| CSS | User interface styling |
| JavaScript | Frontend interactivity |
| SQLite | Database |
| SQLAlchemy | Object-relational mapping |
| Flask-Login | Admin authentication |
| Flask-WTF | Forms and CSRF protection |
| NLTK | Natural Language Processing |
| Scikit-learn | TF-IDF and cosine similarity |

## NLP Methodology

The chatbot uses an FAQ-based retrieval approach.

Processing includes:

1. Text normalization
2. Tokenization
3. Stop-word removal
4. Spelling correction
5. Synonym replacement
6. Stemming
7. TF-IDF vectorization
8. Cosine similarity calculation
9. Similarity threshold and ambiguity checking
10. Response selection

Exact FAQ and alternative question matches are checked
before similarity-based matching.

The similarity threshold is 0.65 and the ambiguity
margin is 0.10.

Unmatched questions are recorded for administrator review.

Conversational context supports selected course-related
follow-up questions.

## Database

The SQLite database contains the following main tables:

- admin
- users
- faqs
- chat_sessions
- chat_messages
- unanswered_questions
- feedback
- enquiries

The supplied FAQ dataset includes 50 demonstration FAQs
across seven categories:

| Category | FAQs |
|----------|------|
| Admissions | 10 |
| Courses | 8 |
| Fees | 8 |
| Examinations | 6 |
| General | 6 |
| Hostel | 6 |
| Placements | 6 |
| Total | 50 |

## Installation Instructions

Python 3.13 is recommended.

Clone the repository:

    git clone https://github.com/Bhuwaneshwary04/Nalanda-College-Assistant.git

    cd Nalanda-College-Assistant

For a private repository, authorized GitHub access is required.

### 1. Create a virtual environment

    python -m venv .venv

### 2. Activate the virtual environment

macOS / Linux:

    source .venv/bin/activate

Windows Command Prompt:

    .venv\Scripts\activate.bat

### 3. Install dependencies

    python -m pip install -r requirements.txt

### 4. Generate a private secret key

Run the following command once for a fresh installation:

    python -c "import secrets; from pathlib import Path; Path('.env').open('x').write('SECRET_KEY=' + secrets.token_hex(32) + '\n')"

If .env already exists, preserve the existing configuration.

### 5. Initialize the database

    python -m flask --app run:app db upgrade

### 6. Create an administrator

    python create_admin.py

Choose your own username and password.
The password must contain 12 to 128 characters.

### 7. Import demonstration FAQs

    python seed_faqs.py

Enter the username of the administrator created above.

This imports 50 demonstration FAQs across seven categories.
The script prevents duplicate imports.

### 8. Start the application

    python -m flask --app run:app run --port 5001

### 9. Open the application

Student homepage:

    http://127.0.0.1:5001/

Admin login:

    http://127.0.0.1:5001/admin/login

Student enquiry:

    http://127.0.0.1:5001/enquiry

## Database Privacy

The GitHub repository does not include the SQLite database,
private secret key, administrator credentials or student records.

A fresh database is created during installation.
Demonstration FAQs are provided in data/demo_faqs.json.

## Demonstration Questions

- Courses offered
- What is the MBA fee?
- What about MCA?
- And BTech?
- How much does MTech cost?
- Is hostal available?
- Is accommodation available?
- Exam timetable

Enable the NLP analysis option in the chatbot interface
to inspect the question-matching process.

## Security Features

- Password hashing
- Admin authentication
- Protected admin routes
- CSRF protection for administrative forms
- HTTPOnly cookies
- SameSite cookie protection
- Environment-based secret key configuration
- POST-based administrative deletion and logout

## Limitations

- The chatbot uses FAQ retrieval rather than a
  generative large language model.
- Response accuracy depends on the available FAQs.
- Conversational context is limited to supported
  follow-up question patterns.
- Spelling correction and similarity matching may
  occasionally produce incorrect matches.
- The application is intended for local academic
  demonstration and is not production-hardened.

## Disclaimer

Nalanda College Assistant is an academic demonstration
project. College information, fees and policies are
illustrative and are not official institutional information.

