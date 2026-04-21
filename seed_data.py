import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "codemaster.settings")
django.setup()

from subjects.models import Subject, Topic
from questions.models import MCQQuestion, MCQOption, CodingQuestion, CodingTestCase, TheoryQuestion
from progress.models import Badge

def clear_db():
    print("Clearing database...")
    Subject.objects.all().delete()
    Badge.objects.all().delete()

def seed_badges():
    print("Seeding badges...")
    Badge.objects.create(name="First Steps", icon="🌱", description="Completed first topic.", condition_type="topics_completed", condition_value=1)
    Badge.objects.create(name="MCQ Master", icon="🎯", description="Answered 10 MCQs correctly.", condition_type="mcqs_correct", condition_value=10)
    Badge.objects.create(name="Code Ninja", icon="🥷", description="Solved 5 coding challenges.", condition_type="coding_solved", condition_value=5)
    Badge.objects.create(name="On Fire", icon="🔥", description="3-Day streak.", condition_type="streak", condition_value=3)

def seed_python_course():
    print("Seeding Python courses...")
    python = Subject.objects.create(name="Python Programming", slug="python", description="Learn Python from scratch to advanced.", icon="bi-filetype-py", is_active=True, order=1)
    
    # Topic 1
    t1 = Topic.objects.create(subject=python, name="Variables & Data Types", slug="variables-data-types", description="Understanding Python variables.", order=1)
    
    # Theory
    TheoryQuestion.objects.create(topic=t1, question_text="What is a dynamically typed language?", answer_text="In a dynamically typed language like Python, the type of a variable is checked during runtime, not compile time. You don't need to specify the type explicitly.", marks=2, difficulty='basic')
    TheoryQuestion.objects.create(topic=t1, question_text="Explain Python Data Types with examples.", answer_text="1. int (e.g. 5)\n2. float (e.g. 3.14)\n3. str (e.g. 'hello')\n4. bool (e.g. True/False)", marks=4, difficulty='basic')

    # MCQ
    mcq1 = MCQQuestion.objects.create(topic=t1, question_text="What is the output of type(10)?", explanation="10 is an integer.", difficulty='basic', order=1)
    MCQOption.objects.create(question=mcq1, option_text="<class 'int'>", is_correct=True, order=1)
    MCQOption.objects.create(question=mcq1, option_text="<class 'float'>", is_correct=False, order=2)
    MCQOption.objects.create(question=mcq1, option_text="<class 'str'>", is_correct=False, order=3)
    
    mcq2 = MCQQuestion.objects.create(topic=t1, question_text="Which of these is a boolean value in Python?", explanation="Booleans in Python are True and False (capitalized).", difficulty='basic', order=2)
    MCQOption.objects.create(question=mcq2, option_text="true", is_correct=False, order=1)
    MCQOption.objects.create(question=mcq2, option_text="True", is_correct=True, order=2)

    # Coding
    cq1 = CodingQuestion.objects.create(
        topic=t1, title="Hello World", description="Print 'Hello, World!' to the console.",
        starter_code="# Print Hello, World!\n", solution_code="print('Hello, World!')",
        difficulty='basic', order=1
    )
    CodingTestCase.objects.create(question=cq1, input_data="", expected_output="Hello, World!\n", order=1)

    cq2 = CodingQuestion.objects.create(
        topic=t1, title="Sum of Two Variables", description="Consider two variables a=5 and b=10. Print their sum.",
        starter_code="a = 5\nb = 10\n# your code here\n", solution_code="a = 5\nb = 10\nprint(a+b)",
        difficulty='basic', order=2
    )
    CodingTestCase.objects.create(question=cq2, input_data="", expected_output="15\n", order=1)

def seed_dsa_course():
    print("Seeding DSA courses...")
    dsa = Subject.objects.create(name="Data Structures & Algorithms", slug="dsa", description="Master DSA with Python.", icon="bi-diagram-3", is_active=True, order=2)
    
    t1 = Topic.objects.create(subject=dsa, name="Arrays & Lists", slug="arrays-lists", description="Learn about Arrays.", order=1)
    TheoryQuestion.objects.create(topic=t1, question_text="What is an Array?", answer_text="An array is a linear data structure that collects elements of the same data type and stores them in contiguous and adjacent memory locations.", marks=2, difficulty='basic')

    cq1 = CodingQuestion.objects.create(
        topic=t1, title="Reverse an Array", description="Given an array arr = [1, 2, 3, 4, 5], print the reversed array using standard Python print().",
        starter_code="arr = [1, 2, 3, 4, 5]\n# your code here\n", solution_code="arr = [1, 2, 3, 4, 5]\nprint(arr[::-1])",
        difficulty='basic', order=1
    )
    CodingTestCase.objects.create(question=cq1, input_data="", expected_output="[5, 4, 3, 2, 1]\n", order=1)

if __name__ == '__main__':
    clear_db()
    seed_badges()
    seed_python_course()
    seed_dsa_course()
    print("✅ Seed data populated successfully!")
